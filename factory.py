import os

from .anthropic_provider import AnthropicProvider
from .base import BaseProvider
from .openai_compatible_provider import OpenAICompatibleProvider


def create_provider(
    provider: str | None = None,
    *,
    anthropic_api_key: str | None = None,
    openai_api_key: str | None = None,
    deepseek_api_key: str | None = None,
    deepseek_base_url: str | None = None,
    mistral_api_key: str | None = None,
    groq_api_key: str | None = None,
    ollama_base_url: str | None = None,
    openai_base_url: str | None = None,
) -> BaseProvider:
    """Create an LLM provider by name.

    Provider is resolved from the first non-None source:
    1. ``provider`` argument
    2. ``LLM_PROVIDER`` env var
    3. ``"anthropic"``

    Each provider's API key and base URL can be passed directly or read
    from environment variables. Explicit kwargs take precedence over env vars.

    Raises:
        ValueError: Unknown provider name.
    """
    name = (provider or os.environ.get("LLM_PROVIDER", "anthropic")).strip().lower()

    def _key(env: str, override: str | None = None) -> str:
        return override if override is not None else os.environ.get(env, "")

    if name == "anthropic":
        return AnthropicProvider(api_key=_key("ANTHROPIC_API_KEY", anthropic_api_key))

    if name == "openai":
        return OpenAICompatibleProvider(
            api_key=_key("OPENAI_API_KEY", openai_api_key),
            base_url=_key("OPENAI_BASE_URL", openai_base_url) or None,
        )

    if name == "deepseek":
        return OpenAICompatibleProvider(
            api_key=_key("DEEPSEEK_API_KEY", deepseek_api_key),
            base_url=_key("DEEPSEEK_BASE_URL", deepseek_base_url)
            or "https://api.deepseek.com",
        )

    if name == "mistral":
        return OpenAICompatibleProvider(
            api_key=_key("MISTRAL_API_KEY", mistral_api_key),
            base_url="https://api.mistral.ai/v1",
        )

    if name == "groq":
        return OpenAICompatibleProvider(
            api_key=_key("GROQ_API_KEY", groq_api_key),
            base_url="https://api.groq.com/openai/v1",
        )

    if name == "ollama":
        base = _key("OLLAMA_BASE_URL", ollama_base_url) or "http://localhost:11434"
        return OpenAICompatibleProvider(
            api_key="ollama",
            base_url=f"{base.rstrip('/')}/v1",
        )

    raise ValueError(f"Unknown LLM provider: {name}")
