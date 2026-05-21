from abc import ABC, abstractmethod


class BaseProvider(ABC):
    """Abstract interface for LLM providers."""

    @abstractmethod
    async def call(
        self,
        prompt: str,
        model: str,
        correlation_id: str,
        max_tokens: int,
        temperature: float,
    ) -> str:
        """Send a prompt to the LLM and return the raw text response."""
        ...
