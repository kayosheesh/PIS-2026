"""Outbound port for domain event publishing."""

from abc import ABC, abstractmethod


class EventPublisher(ABC):
    """Abstraction for publishing application/domain events."""

    @abstractmethod
    def publish(self, event) -> None:
        """Publishes a single event."""
