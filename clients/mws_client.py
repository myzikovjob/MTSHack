import logging
from typing import Any

import httpx

from core.config import settings
from schemas.chat import ChatHistoryRecord
from schemas.content import CommentBase, MaterialBase, MaterialDetailResponse, MaterialRecord, SourceEnum

logger = logging.getLogger(__name__)


class MWSClient:
    def __init__(self, base_url: str, api_token: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_token = api_token
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {self.api_token}"} if api_token else {},
            timeout=20.0,
        )

    async def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        response = await self._client.request(method, path, **kwargs)
        response.raise_for_status()
        return response.json()

    async def list_materials(
        self,
        date_from: str | None = None,
        date_to: str | None = None,
        source: SourceEnum | None = None,
        sort_by: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> list[MaterialRecord]:
        params: dict[str, Any] = {}
        if date_from:
            params["date_from"] = date_from
        if date_to:
            params["date_to"] = date_to
        if source:
            params["source"] = source.value if isinstance(source, SourceEnum) else source
        if sort_by:
            params["sort_by"] = sort_by
        if limit is not None:
            params["limit"] = limit
        if offset is not None:
            params["offset"] = offset
        try:
            data = await self._request("GET", "/materials", params=params or None)
        except Exception as exc:
            logger.error("Ошибка запроса списка материалов MWS: %s", exc)
            return []
        items = data.get("items", data) if isinstance(data, dict) else data
        result: list[MaterialRecord] = []
        for raw in items or []:
            try:
                result.append(MaterialRecord(**raw))
            except Exception:
                continue
        return result

    async def get_material(self, material_id: str) -> MaterialDetailResponse | None:
        try:
            data = await self._request("GET", f"/materials/{material_id}")
        except Exception as exc:
            logger.error("Ошибка получения материала %s: %s", material_id, exc)
            return None
        try:
            return MaterialDetailResponse(**data)
        except Exception as exc:
            logger.error("Ошибка парсинга материала %s: %s", material_id, exc)
            return None

    async def upsert_material(self, material: MaterialBase) -> dict[str, Any] | None:
        payload = material.dict()
        try:
            return await self._request("POST", "/materials/upsert", json=payload)
        except Exception as exc:
            logger.error("Ошибка upsert материала %s: %s", material.external_id, exc)
            return None

    async def list_comments(self, material_external_id: str | None = None, source: SourceEnum | None = None, limit: int | None = None) -> list[dict[str, Any]]:
        params: dict[str, Any] = {}
        if material_external_id:
            params["material_external_id"] = material_external_id
        if source:
            params["source"] = source.value if isinstance(source, SourceEnum) else source
        if limit:
            params["limit"] = limit
        try:
            data = await self._request("GET", "/comments", params=params or None)
        except Exception as exc:
            logger.error("Ошибка получения комментариев: %s", exc)
            return []
        items = data.get("items", data) if isinstance(data, dict) else data
        return items or []

    async def upsert_comment(self, comment: CommentBase) -> dict[str, Any] | None:
        payload = comment.dict()
        try:
            return await self._request("POST", "/comments/upsert", json=payload)
        except Exception as exc:
            logger.error("Ошибка upsert комментария для %s: %s", comment.material_external_id, exc)
            return None

    async def create_chat_history(self, question: str, answer: str, meta: dict | None = None) -> dict[str, Any] | None:
        payload = {"question": question, "answer": answer, "meta": meta}
        try:
            return await self._request("POST", "/chat_history", json=payload)
        except Exception as exc:
            logger.error("Ошибка записи истории чата: %s", exc)
            return None

    async def list_chat_history(self, limit: int = 20) -> list[ChatHistoryRecord]:
        try:
            data = await self._request("GET", "/chat_history", params={"limit": limit})
        except Exception as exc:
            logger.error("Ошибка получения истории чата: %s", exc)
            return []
        items = data.get("items", data) if isinstance(data, dict) else data
        result: list[ChatHistoryRecord] = []
        for raw in items or []:
            try:
                result.append(ChatHistoryRecord(**raw))
            except Exception:
                continue
        return result


mws_client = MWSClient(settings.MWS_API_URL, settings.MWS_API_TOKEN)
