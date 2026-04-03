"""Simple event bus abstractions for microservice communication."""

from collections import defaultdict
from dataclasses import dataclass
import json


class InMemoryEventBus:
    """In-process event bus used for tests and local orchestration."""

    def __init__(self) -> None:
        self._subscribers = defaultdict(list)

    def subscribe(self, event_type, handler) -> None:
        self._subscribers[event_type].append(handler)

    def publish(self, event) -> None:
        for handler in self._subscribers[type(event)]:
            handler(event)


@dataclass(frozen=True)
class RabbitMQConfig:
    """Connection parameters for RabbitMQ deployment."""

    host: str = "rabbitmq"
    port: int = 5672
    exchange: str = "mini_lms_events"
    username: str = "guest"
    password: str = "guest"


class RabbitMQPublisher:
    """Documentation-oriented publisher stub for docker deployment."""

    def __init__(self, config: RabbitMQConfig | None = None) -> None:
        self._config = config or RabbitMQConfig()

    def publish(self, routing_key: str, payload: dict) -> str:
        message = json.dumps(payload, ensure_ascii=True)
        return (
            f"publish exchange={self._config.exchange} "
            f"routing_key={routing_key} payload={message}"
        )
