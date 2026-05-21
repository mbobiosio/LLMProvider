"""Exception hierarchy for LLM provider calls."""


class ModelError(Exception):
    """Transient model failure — eligible for retry."""

    def __init__(self, message: str, correlation_id: str = "") -> None:
        self.correlation_id = correlation_id
        super().__init__(f"[{correlation_id}] {message}" if correlation_id else message)


class PermanentModelError(Exception):
    """Non-retryable failure — bad model ID, auth error, etc.

    Intentionally NOT a subclass of ModelError so retry decorators
    that catch ModelError do not catch this.
    """

    def __init__(self, message: str, correlation_id: str = "") -> None:
        self.correlation_id = correlation_id
        super().__init__(f"[{correlation_id}] {message}" if correlation_id else message)


class CircuitBreakerError(Exception):
    """Circuit is open — too many recent failures."""

    def __init__(self, message: str, correlation_id: str = "") -> None:
        self.correlation_id = correlation_id
        super().__init__(f"[{correlation_id}] {message}" if correlation_id else message)
