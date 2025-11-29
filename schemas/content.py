from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import AnyHttpUrl, BaseModel, Field


class SourceEnum(str, Enum):
    youtube = "youtube"
    vk = "vk"
    tg = "tg"
    habr = "habr"


class AIInsights(BaseModel):
    summary: Optional[str] = None
    key_themes: Optional[list[str]] = None
    recommendations: Optional[str] = None


class MaterialBase(BaseModel):
    external_id: str
    source: SourceEnum
    title: str
    url: AnyHttpUrl | str
    published_at: datetime
    views: int = 0
    likes: int = 0
    comments_count: int = 0
    shares: int = 0
    engagement_rate: float = 0.0
    sentiment_overall: float | str | None = None
    top_themes: Optional[str] = None
    ai_recommendations: Optional[str] = None


class MaterialRecord(MaterialBase):
    id: str = Field(...)


class CommentBase(BaseModel):
    material_external_id: str
    source: SourceEnum
    text: str
    created_at: datetime
    sentiment: Optional[str] = None
    topic: Optional[str] = None


class CommentRecord(CommentBase):
    id: str | None = None


class MaterialDetailResponse(MaterialRecord):
    comments: list[CommentRecord] = Field(default_factory=list)
    ai_insights: Optional[AIInsights] = None
