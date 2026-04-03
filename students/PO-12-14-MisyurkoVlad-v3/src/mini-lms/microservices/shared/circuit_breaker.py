"""Minimal circuit breaker for inter-service HTTP calls."""

from time import monotonic


class CircuitBreakerError(RuntimeError):
    """Raised when the breaker is open and call is blocked."""


class CircuitBreaker:
    """Small stateful circuit breaker with fallback support."""

    def __init__(self, fail_max: int = 3, reset_timeout: float = 5.0) -> None:
        self._fail_max = fail_max
        self._reset_timeout = reset_timeout
        self._failure_count = 0
        self._opened_at: float | None = None

    def call(self, func, fallback=None):
        if self.is_open():
            if fallback is not None:
                return fallback()
            raise CircuitBreakerError("Circuit is open")

        try:
            result = func()
        except Exception:
            self._failure_count += 1
            if self._failure_count >= self._fail_max:
                self._opened_at = monotonic()
            if fallback is not None:
                return fallback()
            raise

        self._failure_count = 0
        self._opened_at = None
        return result

    def is_open(self) -> bool:
        if self._opened_at is None:
            return False
        if monotonic() - self._opened_at >= self._reset_timeout:
            self._opened_at = None
            self._failure_count = 0
            return False
        return True
