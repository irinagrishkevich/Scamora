"""Реализация LLM-провайдера поверх Anthropic API."""

from __future__ import annotations

from anthropic import AsyncAnthropic
from tenacity import retry, stop_after_attempt, wait_exponential

from app.llm.base import LLMMessage


class AnthropicProvider:
    """Провайдер Anthropic (Claude). Реализует протокол `LLMProvider`."""

    def __init__(self, api_key: str, model: str, timeout: int = 30) -> None:
        self.model = model
        self._client = AsyncAnthropic(api_key=api_key, timeout=timeout)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    async def complete(
        self, messages: list[LLMMessage], *, temperature: float = 0.0
    ) -> str:
        system = "\n".join(m.content for m in messages if m.role == "system")
        chat = [
            {"role": m.role, "content": m.content}
            for m in messages
            if m.role in ("user", "assistant")
        ]
        response = await self._client.messages.create(
            model=self.model,
            max_tokens=1024,
            temperature=temperature,
            system=system or None,
            messages=chat,  # type: ignore[arg-type]
        )
        parts = [block.text for block in response.content if block.type == "text"]
        return "".join(parts)
