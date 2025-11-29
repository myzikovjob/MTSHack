import asyncio
import logging
from datetime import datetime, timedelta
from typing import Any, Callable, Coroutine

import httpx

from clients.media_base import MediaSourceClient, build_media_clients
from clients.mws_client import mws_client
from core.config import settings
from schemas.content import CommentBase, MaterialBase, SourceEnum
from schemas.sync import SyncResult, SyncSourceResult

logger = logging.getLogger(__name__)


class SyncService:
    def __init__(self, media_clients: dict | None = None) -> None:
        self.media_clients: dict = media_clients or build_media_clients()

    async def _with_retry(self, func: Callable[[], Coroutine[Any, Any, Any]]) -> Any:
        last_error: Exception | None = None
        for attempt in range(1, settings.RETRY_COUNT + 1):
            try:
                return await func()
            except httpx.HTTPStatusError as exc:
                status = exc.response.status_code
                if 400 <= status < 500:
                    raise
                last_error = exc
            except (httpx.RequestError, asyncio.TimeoutError) as exc:
                last_error = exc
            if attempt < settings.RETRY_COUNT:
                await asyncio.sleep(settings.RETRY_DELAY_SECONDS)
        if last_error:
            raise last_error
        return None

    def _calc_engagement(self, material: MaterialBase) -> float:
        interactions = material.likes + material.comments_count + material.shares
        views = material.views if material.views > 0 else 1
        return round(interactions / views, 4)

    async def _process_material(self, material: MaterialBase) -> bool:
        material.engagement_rate = self._calc_engagement(material)
        result = await mws_client.upsert_material(material)
        return result is not None

    async def _process_comments(self, client: MediaSourceClient, material: MaterialBase) -> int:
        comments: list[CommentBase] = await self._with_retry(
            lambda: client.fetch_comments(material.external_id, settings.COMMENTS_LIMIT)
        )
        saved = 0
        for comment in comments:
            comment.source = material.source
            saved_comment = await mws_client.upsert_comment(comment)
            if saved_comment:
                saved += 1
        return saved

    async def run_full_sync(
        self,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        sources: list[SourceEnum] | None = None,
    ) -> SyncResult:
        if not date_from and not date_to:
            date_to = datetime.utcnow()
            date_from = date_to - timedelta(days=7)
        results: list[SyncSourceResult] = []
        selected_clients = (
            {k: v for k, v in self.media_clients.items() if k in sources} if sources else self.media_clients
        )
        for source, client in selected_clients.items():
            materials_updated = 0
            comments_updated = 0
            status = "ok"
            error_msg = None
            try:
                materials: list[MaterialBase] = await self._with_retry(
                    lambda: client.fetch_materials(date_from, date_to)
                )
                for material in materials:
                    try:
                        success = await self._with_retry(lambda: self._process_material(material))
                        if success:
                            materials_updated += 1
                        comments_updated += await self._process_comments(client, material)
                    except Exception as exc:
                        logger.error("Ошибка обработки материала %s: %s", material.external_id, exc)
                        continue
            except Exception as exc:
                status = "failed"
                error_msg = str(exc)
                logger.error("Ошибка синка источника %s: %s", source.value if hasattr(source, "value") else source, exc)
            results.append(
                SyncSourceResult(
                    source=source.value if hasattr(source, "value") else str(source),
                    materials_updated=materials_updated,
                    comments_updated=comments_updated,
                    status=status,
                    error=error_msg,
                )
            )
        return SyncResult(results=results)


sync_service = SyncService()
