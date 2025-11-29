import logging
from datetime import datetime

from clients.media_base import MediaSourceClient
from schemas.content import CommentBase, MaterialBase, SourceEnum

logger = logging.getLogger(__name__)


class YouTubeMediaClient(MediaSourceClient):
    source = SourceEnum.youtube

    async def fetch_materials(self, date_from: datetime | None, date_to: datetime | None) -> list[MaterialBase]:
        params = {}
        if date_from:
            params["date_from"] = date_from.isoformat()
        if date_to:
            params["date_to"] = date_to.isoformat()
        try:
            data = await self._get("/materials", params=params or None)
        except Exception as exc:
            logger.error("Ошибка запроса YouTube: %s", exc)
            return []
        items = data.get("items", []) if isinstance(data, dict) else []
        return [self._build_material(item) for item in items]

    async def fetch_comments(self, material_external_id: str, limit: int) -> list[CommentBase]:
        params = {"material_id": material_external_id, "limit": limit}
        try:
            data = await self._get("/comments", params=params)
        except Exception as exc:
            logger.error("Ошибка загрузки комментариев YouTube: %s", exc)
            return []
        items = data.get("items", []) if isinstance(data, dict) else []
        return [self._build_comment(item, material_external_id) for item in items]
