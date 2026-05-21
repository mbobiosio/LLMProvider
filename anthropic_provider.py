from anthropic import AsyncAnthropic
from anthropic.types import MessageParam

from .base import BaseProvider
from .exceptions import ModelError


class AnthropicProvider(BaseProvider):
    """LLM provider wrapping AsyncAnthropic.messages.create."""

    def __init__(self, api_key: str) -> None:
        self._client = AsyncAnthropic(api_key=api_key)

    async def call(
        self,
        prompt: str,
        model: str,
        correlation_id: str,
        max_tokens: int,
        temperature: float,
    ) -> str:
        messages: list[MessageParam] = [{"role": "user", "content": prompt}]
        response = await self._client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=messages,
        )

        if not response.content or not isinstance(response.content, list):
            raise ModelError("Invalid response structure", correlation_id)

        content_block = response.content[0]
        if not hasattr(content_block, "text"):
            raise ModelError(
                f"Unexpected content type: {type(content_block)}", correlation_id
            )

        return content_block.text.strip()
