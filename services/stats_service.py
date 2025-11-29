import logging
from typing import Optional

from clients.mws_client import mws_client
from schemas.content import MaterialRecord, SourceEnum
from schemas.stats import StatsFilters, StatsSummary, TopPost

logger = logging.getLogger(__name__)


class StatsService:
    def __init__(self, top_limit: int = 5) -> None:
        self.top_limit = top_limit

    def _build_top_posts(self, materials: list[MaterialRecord]) -> list[TopPost]:
        sorted_materials = sorted(materials, key=lambda m: m.views, reverse=True)
        result: list[TopPost] = []
        for item in sorted_materials[: self.top_limit]:
            result.append(
                TopPost(
                    id=item.id,
                    title=item.title,
                    source=item.source,
                    views=item.views,
                    likes=item.likes,
                    comments_count=item.comments_count,
                    engagement_rate=item.engagement_rate,
                )
            )
        return result

    def _build_negative_posts(self, materials: list[MaterialRecord]) -> list[TopPost]:
        negative_candidates = [m for m in materials if isinstance(m.sentiment_overall, (int, float)) and m.sentiment_overall < 0]
        sorted_materials = sorted(negative_candidates, key=lambda m: float(m.sentiment_overall), reverse=False)
        result: list[TopPost] = []
        for item in sorted_materials[: self.top_limit]:
            result.append(
                TopPost(
                    id=item.id,
                    title=item.title,
                    source=item.source,
                    views=item.views,
                    likes=item.likes,
                    comments_count=item.comments_count,
                    engagement_rate=item.engagement_rate,
                )
            )
        return result

    async def get_summary(self, filters: StatsFilters) -> StatsSummary:
        materials = await mws_client.list_materials(
            date_from=filters.date_from.isoformat() if filters.date_from else None,
            date_to=filters.date_to.isoformat() if filters.date_to else None,
            source=filters.source,
        )
        total_views = sum(m.views for m in materials)
        total_likes = sum(m.likes for m in materials)
        total_comments = sum(m.comments_count for m in materials)
        total_shares = sum(m.shares for m in materials)

        top_posts = self._build_top_posts(materials)
        most_negative = self._build_negative_posts(materials)

        return StatsSummary(
            total_views=total_views,
            total_likes=total_likes,
            total_comments=total_comments,
            total_shares=total_shares,
            top_posts=top_posts,
            most_negative_posts=most_negative or None,
        )


stats_service = StatsService()
