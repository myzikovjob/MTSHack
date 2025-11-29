import asyncio
import logging

from fastapi import APIRouter, Depends, FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.routers import chat, content, health, stats, sync
from core.auth import verify_api_key
from core.config import settings
from core.logging import configure_logging
from services.sync_service import sync_service

configure_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="Content Registry", version="0.1.0")

app.mount("/static", StaticFiles(directory="static", html=True), name="static")


@app.get("/", include_in_schema=False)
async def index() -> FileResponse:
    return FileResponse("static/index.html")


api_router = APIRouter(prefix="/api", dependencies=[Depends(verify_api_key)])
api_router.include_router(content.router)
api_router.include_router(stats.router)
api_router.include_router(chat.router)
api_router.include_router(sync.router)
app.include_router(api_router)
app.include_router(health.router)


async def _sync_loop() -> None:
    await asyncio.sleep(settings.SYNC_INTERVAL_SECONDS)
    while True:
        try:
            await sync_service.run_full_sync()
        except Exception as exc:
            logger.error("Фоновый синк завершился с ошибкой: %s", exc)
        await asyncio.sleep(settings.SYNC_INTERVAL_SECONDS)


@app.on_event("startup")
async def startup_event() -> None:
    asyncio.create_task(_sync_loop())
