"""Composite publisher for fan-out event delivery."""

from src.application.port.outbound.event_publisher import EventPublisher


class CompositeEventPublisher(EventPublisher):
    """Delivers each event to multiple downstream publishers."""

    def __init__(self, publishers) -> None:
        self._publishers = list(publishers)

    def publish(self, event) -> None:
        for publisher in self._publishers:
            publisher.publish(event)
