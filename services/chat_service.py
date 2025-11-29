import logging
from datetime import datetime
from typing import Any, Optional

from clients.mws_client import mws_client
from core.config import settings
from schemas.chat import ChatAnswer, ChatQuery
from schemas.content import MaterialRecord, SourceEnum
from schemas.stats import StatsFilters
from services.llm_service import llm_service
from services.stats_service import stats_service

logger = logging.getLogger(__name__)


class ChatService:
    def __init__(self) -> None:
        self.posts_limit = settings.LLM_MAX_POSTS_IN_CONTEXT

    async def _load_materials_for_context(self, filters: StatsFilters) -> list[MaterialRecord]:
        materials = await mws_client.list_materials(
            date_from=filters.date_from.isoformat() if filters.date_from else None,
            date_to=filters.date_to.isoformat() if filters.date_to else None,
            source=filters.source,
            sort_by="views",
            limit=self.posts_limit,
        )
        return materials[: self.posts_limit]

    async def _load_comments_preview(self, materials: list[MaterialRecord]) -> dict[str, list[str]]:
        preview: dict[str, list[str]] = {}
        for material in materials:
            comments = await mws_client.list_comments(material_external_id=material.external_id, source=material.source, limit=5)
            preview[material.external_id] = [c.get("text", "") for c in comments[:5] if isinstance(c, dict)]
        return preview

    def _build_prompt(
        self,
        question: str,
        filters: StatsFilters,
        stats_summary: Any,
        materials: list[MaterialRecord],
        comments_preview: dict[str, list[str]],
    ) -> str:
        lines = []
        lines.append("Ты аналитик, который оценивает контент и комментарии. Отвечай всегда по-русски, коротко и понятно.")
        if filters.date_from or filters.date_to or filters.source:
            lines.append(
                f"Фильтры: источник={filters.source.value if filters.source else 'все'}, "
                f"с {filters.date_from.isoformat() if filters.date_from else 'начало'} "
                f"до {filters.date_to.isoformat() if filters.date_to else 'текущая дата'}."
            )
        lines.append(
            f"Агрегаты: просмотры={stats_summary.total_views}, лайки={stats_summary.total_likes}, "
            f"комментарии={stats_summary.total_comments}, репосты={stats_summary.total_shares}."
        )
        if materials:
            lines.append("Посты для контекста:")
        for idx, material in enumerate(materials, start=1):
            lines.append(
                f"{idx}) [{material.source}] {material.title} "
                f"(views={material.views}, likes={material.likes}, comments={material.comments_count}, er={material.engagement_rate})."
            )
            comment_lines = comments_preview.get(material.external_id) or []
            if comment_lines:
                sliced = comment_lines[:3]
                lines.append("Комментарии: " + " | ".join(sliced))
        if stats_summary.most_negative_posts:
            titles = ", ".join(p.title for p in stats_summary.most_negative_posts)
            lines.append(f"Негативные посты: {titles}.")
        lines.append(f"Вопрос пользователя: {question}")
        lines.append("Сформулируй понятный ответ с выводами и рекомендациями.")
        return "\n".join(lines)

    async def handle_query(self, payload: ChatQuery) -> ChatAnswer:
        filters = StatsFilters(date_from=payload.date_from, date_to=payload.date_to, source=payload.source)
        stats_summary = await stats_service.get_summary(filters)
        materials = await self._load_materials_for_context(filters)
        comments_preview = await self._load_comments_preview(materials)
        prompt = self._build_prompt(payload.question, filters, stats_summary, materials, comments_preview)
        answer = await llm_service.generate_answer(prompt)
        meta = {
            "filters": filters.dict(),
            "materials": [m.external_id for m in materials],
        }
        await mws_client.create_chat_history(question=payload.question, answer=answer, meta=meta)
        return ChatAnswer(answer=answer)


chat_service = ChatService()
