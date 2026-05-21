from openai import AsyncOpenAI
from openai.types.chat import ChatCompletionUserMessageParam

from .base import BaseProvider
from .exceptions import ModelError


class OpenAICompatibleProvider(BaseProvider):
    """LLM provider wrapping AsyncOpenAI.chat.completions.create.

    Works for OpenAI, DeepSeek, Groq, Ollama, Mistral, and any other
    OpenAI-compatible API — just pass the appropriate base_url.
    """

    def __init__(self, api_key: str, base_url: str | None = None) -> None:
        kwargs: dict = {"api_key": api_key}
        if base_url is not None:
            kwargs["base_url"] = base_url
        self._client = AsyncOpenAI(**kwargs)

    async def call(
        self,
        prompt: str,
        model: str,
        correlation_id: str,
        max_tokens: int,
        temperature: float,
    ) -> str:
        messages: list[ChatCompletionUserMessageParam] = [
            {"role": "user", "content": prompt}
        ]
        response = await self._client.chat.completions.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=messages,
        )

        if not response.choices:
            raise ModelError("No response choices returned", correlation_id)

        content = response.choices[0].message.content
        if content is None:
            raise ModelError("Response content is None", correlation_id)

        return content.strip()
