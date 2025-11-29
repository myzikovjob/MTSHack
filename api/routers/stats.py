from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Query

from schemas.content import SourceEnum
from schemas.stats import StatsFilters, StatsSummary
from services.stats_service import stats_service

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/summary", response_model=StatsSummary)
async def stats_summary(
    date_from: Optional[datetime] = Query(default=None),
    date_to: Optional[datetime] = Query(default=None),
    source: Optional[SourceEnum] = Query(default=None),
) -> StatsSummary:
    filters = StatsFilters(date_from=date_from, date_to=date_to, source=source)
    return await stats_service.get_summary(filters)
