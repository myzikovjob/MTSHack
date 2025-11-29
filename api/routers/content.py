from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from clients.mws_client import mws_client
from core.config import settings
from schemas.content import CommentRecord, MaterialDetailResponse, MaterialRecord, SourceEnum

router = APIRouter(prefix="/content", tags=["content"])


@router.get("", response_model=list[MaterialRecord])
async def list_content(
    date_from: Optional[datetime] = Query(default=None),
    date_to: Optional[datetime] = Query(default=None),
    source: Optional[SourceEnum] = Query(default=None),
    sort_by: Optional[str] = Query(default=None, regex="^(views|likes|engagement)$"),
    limit: Optional[int] = Query(default=50, ge=1, le=500),
    offset: Optional[int] = Query(default=0, ge=0),
) -> list[MaterialRecord]:
    materials = await mws_client.list_materials(
        date_from=date_from.isoformat() if date_from else None,
        date_to=date_to.isoformat() if date_to else None,
        source=source,
        sort_by=sort_by,
        limit=limit,
        offset=offset,
    )
    return materials


@router.get("/{material_id}", response_model=MaterialDetailResponse)
async def get_content_detail(material_id: str) -> MaterialDetailResponse:
    material = await mws_client.get_material(material_id)
    if not material:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Материал не найден")
    if not material.comments:
        comments = await mws_client.list_comments(
            material_external_id=material.external_id, source=material.source, limit=settings.COMMENTS_LIMIT
        )
        parsed_comments = []
        for raw in comments:
            try:
                parsed_comments.append(CommentRecord(**raw))
            except Exception:
                continue
        material.comments = parsed_comments
    return material
