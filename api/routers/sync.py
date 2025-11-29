from typing import Optional

from fastapi import APIRouter, Body

from schemas.content import SourceEnum
from schemas.sync import SyncResult
from services.sync_service import sync_service

router = APIRouter(prefix="/sync", tags=["sync"])


@router.post("", response_model=SyncResult)
async def manual_sync(source: Optional[SourceEnum] = Body(default=None)) -> SyncResult:
    sources = [source] if source else None
    return await sync_service.run_full_sync(sources=sources)
