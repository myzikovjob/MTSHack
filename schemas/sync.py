from pydantic import BaseModel


class SyncSourceResult(BaseModel):
    source: str
    materials_updated: int
    comments_updated: int
    status: str
    error: str | None = None


class SyncResult(BaseModel):
    results: list[SyncSourceResult]
