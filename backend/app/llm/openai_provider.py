"""Реализация LLM-провайдера поверх OpenAI API."""

from __future__ import annotations

from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from app.llm.base import LLMMessage


class OpenAIProvider:
    """Провайдер OpenAI. Реализует протокол `LLMProvider`."""

    def __init__(self, api_key: str, model: str, timeout: int = 30) -> None:
        self.model = model
        self._client = AsyncOpenAI(api_key=api_key, timeout=timeout)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    async def complete(
        self, messages: list[LLMMessage], *, temperature: float = 0.0
    ) -> str:
        response = await self._client.chat.completions.create(
            model=self.model,
            temperature=temperature,
            messages=[{"role": m.role, "content": m.content} for m in messages],  # type: ignore[misc]
        )
        return response.choices[0].message.content or ""
