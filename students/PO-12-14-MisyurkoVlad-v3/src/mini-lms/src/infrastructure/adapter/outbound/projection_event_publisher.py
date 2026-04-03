"""Event publisher that updates CQRS projections."""

from src.application.port.outbound.event_publisher import EventPublisher


class ProjectionEventPublisher(EventPublisher):
    """Routes domain events into projection handlers."""

    def __init__(self, projection) -> None:
        self._projection = projection

    def publish(self, event) -> None:
        self._projection.project(event)
