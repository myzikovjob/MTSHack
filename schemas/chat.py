from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from schemas.content import SourceEnum


class ChatQuery(BaseModel):
    question: str
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    source: Optional[SourceEnum] = None


class ChatAnswer(BaseModel):
    answer: str


class ChatHistoryRecord(BaseModel):
    id: str
    created_at: datetime
    question: str
    answer: str
    meta: Optional[dict] = Field(default=None)
