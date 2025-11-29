import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any

import httpx

from core.config import settings
from schemas.content import CommentBase, MaterialBase, SourceEnum

logger = logging.getLogger(__name__)


class MediaSourceClient(ABC):
    source: SourceEnum

    def __init__(self, base_url: str, api_key: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self._client = httpx.AsyncClient(base_url=self.base_url, timeout=20.0)

    async def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
            headers["X-API-Key"] = self.api_key
        response = await self._client.get(path, params=params, headers=headers)
        response.raise_for_status()
        return response.json()

    def _normalize_datetime(self, value: Any) -> datetime:
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            try:
                return datetime.fromisoformat(value)
            except ValueError:
                return datetime.utcnow()
        return datetime.utcnow()

    def _build_material(self, raw: dict[str, Any]) -> MaterialBase:
        return MaterialBase(
            external_id=str(raw.get("external_id") or raw.get("id") or raw.get("post_id") or ""),
            source=self.source,
            title=str(raw.get("title") or raw.get("text") or ""),
            url=str(raw.get("url") or raw.get("link") or ""),
            published_at=self._normalize_datetime(raw.get("published_at") or raw.get("date")),
            views=int(raw.get("views") or 0),
            likes=int(raw.get("likes") or 0),
            comments_count=int(raw.get("comments_count") or raw.get("comments") or 0),
            shares=int(raw.get("shares") or 0),
            engagement_rate=float(raw.get("engagement_rate") or 0.0),
            sentiment_overall=raw.get("sentiment_overall"),
            top_themes=raw.get("top_themes"),
            ai_recommendations=raw.get("ai_recommendations"),
        )

    def _build_comment(self, raw: dict[str, Any], material_external_id: str) -> CommentBase:
        return CommentBase(
            material_external_id=material_external_id,
            source=self.source,
            text=str(raw.get("text") or ""),
            created_at=self._normalize_datetime(raw.get("created_at") or raw.get("date")),
            sentiment=raw.get("sentiment"),
            topic=raw.get("topic"),
        )

    @abstractmethod
    async def fetch_materials(self, date_from: datetime | None, date_to: datetime | None) -> list[MaterialBase]:
        raise NotImplementedError

    @abstractmethod
    async def fetch_comments(self, material_external_id: str, limit: int) -> list[CommentBase]:
        raise NotImplementedError


def build_media_clients() -> dict[SourceEnum, MediaSourceClient]:
    youtube = YouTubeMediaClient(settings.MEDIA_YOUTUBE_API_URL, settings.MEDIA_YOUTUBE_API_KEY)
    vk = VkMediaClient(settings.MEDIA_VK_API_URL, settings.MEDIA_VK_API_KEY)
    tg = TelegramMediaClient(settings.MEDIA_TG_API_URL, settings.MEDIA_TG_API_KEY)
    habr = HabrMediaClient(settings.MEDIA_HABR_API_URL, settings.MEDIA_HABR_API_KEY)
    return {
        SourceEnum.youtube: youtube,
        SourceEnum.vk: vk,
        SourceEnum.tg: tg,
        SourceEnum.habr: habr,
    }


# Импорты внизу, чтобы избежать циклов
from clients.youtube_client import YouTubeMediaClient  # noqa: E402
from clients.vk_client import VkMediaClient  # noqa: E402
from clients.tg_client import TelegramMediaClient  # noqa: E402
from clients.habr_client import HabrMediaClient  # noqa: E402
