"""Logging event publisher adapter."""

from src.application.port.outbound.event_publisher import EventPublisher


class LoggingEventPublisher(EventPublisher):
    """Prints published events for demonstration purposes."""

    def publish(self, event) -> None:
        print(f"[Event] Published {event.__class__.__name__}: {event}")
