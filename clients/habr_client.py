import logging
from datetime import datetime

from clients.media_base import MediaSourceClient
from schemas.content import CommentBase, MaterialBase, SourceEnum

logger = logging.getLogger(__name__)


class HabrMediaClient(MediaSourceClient):
    source = SourceEnum.habr

    async def fetch_materials(self, date_from: datetime | None, date_to: datetime | None) -> list[MaterialBase]:
        params = {}
        if date_from:
            params["published_after"] = date_from.isoformat()
        if date_to:
            params["published_before"] = date_to.isoformat()
        try:
            data = await self._get("/articles", params=params or None)
        except Exception as exc:
            logger.error("Ошибка запроса Habr: %s", exc)
            return []
        items = data.get("items", []) if isinstance(data, dict) else []
        return [self._build_material(item) for item in items]

    async def fetch_comments(self, material_external_id: str, limit: int) -> list[CommentBase]:
        params = {"article_id": material_external_id, "limit": limit}
        try:
            data = await self._get("/comments", params=params)
        except Exception as exc:
            logger.error("Ошибка загрузки комментариев Habr: %s", exc)
            return []
        items = data.get("items", []) if isinstance(data, dict) else []
        return [self._build_comment(item, material_external_id) for item in items]
