from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from schemas.content import SourceEnum


class TopPost(BaseModel):
    id: str
    title: str
    source: SourceEnum
    views: int
    likes: int
    comments_count: int
    engagement_rate: float


class StatsSummary(BaseModel):
    total_views: int
    total_likes: int
    total_comments: int
    total_shares: int
    top_posts: list[TopPost]
    most_negative_posts: Optional[list[TopPost]] = None


class StatsFilters(BaseModel):
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    source: Optional[SourceEnum] = None
