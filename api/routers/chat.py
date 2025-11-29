from fastapi import APIRouter, Body

from schemas.chat import ChatAnswer, ChatQuery
from services.chat_service import chat_service

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/query", response_model=ChatAnswer)
async def chat_query(payload: ChatQuery = Body(...)) -> ChatAnswer:
    return await chat_service.handle_query(payload)
