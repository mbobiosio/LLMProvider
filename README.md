# LLMProvider

Async multi-provider LLM abstraction layer. One interface, six backends.

## Supported providers

| Provider | SDK | Notes |
|----------|-----|-------|
| Anthropic | `anthropic` | Messages API |
| OpenAI | `openai` | Chat completions |
| DeepSeek | `openai` | OpenAI-compatible |
| Mistral | `openai` | OpenAI-compatible |
| Groq | `openai` | OpenAI-compatible |
| Ollama | `openai` | Local, OpenAI-compatible |

## Install

```bash
# Requires Python 3.14+
pip install -e .
```

## Quick start

```python
import asyncio
from llmprovider import create_provider

async def main():
    provider = create_provider("anthropic")  # or set LLM_PROVIDER env var

    response = await provider.call(
        prompt="Explain async/await in three sentences.",
        model="claude-sonnet-4-6-20250514",
        correlation_id="req-001",
        max_tokens=512,
        temperature=0.7,
    )
    print(response)

asyncio.run(main())
```

## Env vars

```bash
LLM_PROVIDER=anthropic          # default provider (anthropic if unset)

# Provider-specific keys
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
DEEPSEEK_API_KEY=sk-...
DEEPSEEK_BASE_URL=https://api.deepseek.com   # optional
MISTRAL_API_KEY=...
GROQ_API_KEY=gsk_...
OLLAMA_BASE_URL=http://localhost:11434       # optional
```

Pass keys directly to `create_provider()` to override env vars:

```python
provider = create_provider("deepseek", deepseek_api_key="sk-...")
```

## Exception hierarchy

```
ModelError              ← transient, retryable
PermanentModelError     ← bad model, auth failure — do not retry
CircuitBreakerError     ← circuit open, too many failures
```

`PermanentModelError` intentionally does **not** subclass `ModelError` so retry decorators catching `ModelError` don't pick it up.

```python
from llmprovider.exceptions import ModelError, PermanentModelError

try:
    response = await provider.call(...)
except PermanentModelError:
    raise  # caller sees it, no retry
except ModelError:
    # transient — retry with backoff
    ...
```

## Database config (optional)

Run `migrations/ai_provider_tables.sql` to manage providers and model fallback chains at the database level:

```sql
-- Tables seeded by migration
ai.providers   -- provider name, api_key_env, base_url, is_active
ai.models      -- provider_id, model_type (primary|fallback), model_id
```

## Architecture

```
BaseProvider  (ABC)
├── AnthropicProvider     — wraps AsyncAnthropic
└── OpenAICompatibleProvider — wraps AsyncOpenAI (OpenAI, DeepSeek, Mistral, Groq, Ollama)

factory.create_provider(name, **kwargs) → BaseProvider
```

Each provider exposes a single async method:

```python
async def call(
    self,
    prompt: str,
    model: str,
    correlation_id: str,
    max_tokens: int,
    temperature: float,
) -> str: ...
```

## License

MIT
