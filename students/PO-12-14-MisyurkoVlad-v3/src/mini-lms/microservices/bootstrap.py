"""Wires local microservice apps for tests and demos."""

from fastapi.testclient import TestClient

from microservices.assignment_service.app import (
    InMemoryAssignmentStore,
    create_app as create_assignment_app,
)
from microservices.notification_service.app import (
    InMemoryNotificationStore,
    create_app as create_notification_app,
)
from microservices.submission_service.app import AssignmentGateway, create_app as create_submission_app
from microservices.shared.event_bus import InMemoryEventBus
from microservices.shared.events import SubmissionGraded, SubmissionSubmitted


def build_microservice_system():
    """Creates three bounded contexts and connects them through an event bus."""

    event_bus = InMemoryEventBus()

    assignment_app = create_assignment_app(InMemoryAssignmentStore())
    notification_app = create_notification_app(InMemoryNotificationStore())

    assignment_client = TestClient(assignment_app)

    def fetch_assignment(assignment_id: str) -> dict:
        response = assignment_client.get(f"/assignments/{assignment_id}")
        response.raise_for_status()
        return response.json()

    submission_app = create_submission_app(
        assignment_gateway=AssignmentGateway(fetch_assignment),
        event_bus=event_bus,
    )

    projection = notification_app.state.notification_projection
    event_bus.subscribe(SubmissionSubmitted, projection.on_submission_submitted)
    event_bus.subscribe(SubmissionGraded, projection.on_submission_graded)

    return {
        "assignment_app": assignment_app,
        "submission_app": submission_app,
        "notification_app": notification_app,
        "event_bus": event_bus,
    }
