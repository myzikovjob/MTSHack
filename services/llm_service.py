import logging

import httpx

from core.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self) -> None:
        self.client = httpx.AsyncClient(timeout=60.0)
        self.model = "openai/gpt-oss-120b"

    async def generate_answer(self, prompt: str) -> str:
        if not settings.LLM_API_URL or not settings.LLM_API_KEY:
            return "LLM недоступна. Заполните настройки LLM_API_URL и LLM_API_KEY."
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "Ты аналитик контента. Отвечай по-русски кратко и по делу."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
        }
        headers = {
            "Authorization": f"Bearer {settings.LLM_API_KEY}",
            "Content-Type": "application/json",
        }
        try:
            response = await self.client.post(settings.LLM_API_URL, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            choice = (data.get("choices") or [{}])[0]
            message = choice.get("message") or {}
            content = message.get("content") or data.get("response")
            if not content:
                return "LLM не вернула ответ."
            return str(content).strip()
        except Exception as exc:
            logger.error("Ошибка вызова LLM: %s", exc)
            return "Не удалось получить ответ от модели. Попробуйте позже."


llm_service = LLMService()
