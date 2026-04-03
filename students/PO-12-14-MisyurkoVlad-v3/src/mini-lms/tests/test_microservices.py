from fastapi import HTTPException
from fastapi.testclient import TestClient

from microservices.assignment_service.app import InMemoryAssignmentStore, create_app as create_assignment_app
from microservices.bootstrap import build_microservice_system
from microservices.shared.circuit_breaker import CircuitBreaker
from microservices.submission_service.app import AssignmentGateway


def test_submission_event_reaches_notification_service():
    system = build_microservice_system()
    submission_client = TestClient(system["submission_app"])
    notification_client = TestClient(system["notification_app"])

    response = submission_client.post(
        "/submissions",
        json={"assignment_id": "assignment-001", "student_id": "student-001"},
    )

    assert response.status_code == 201

    notifications = notification_client.get("/notifications")

    assert notifications.status_code == 200
    assert len(notifications.json()) == 1
    assert "accepted" in notifications.json()[0]["message"]


def test_grading_event_creates_second_notification():
    system = build_microservice_system()
    submission_client = TestClient(system["submission_app"])
    notification_client = TestClient(system["notification_app"])

    create_response = submission_client.post(
        "/submissions",
        json={"assignment_id": "assignment-001", "student_id": "student-007"},
    )
    submission_id = create_response.json()["submission_id"]

    grade_response = submission_client.post(
        f"/submissions/{submission_id}/grade",
        json={"grade": 91},
    )

    assert grade_response.status_code == 200

    notifications = notification_client.get("/notifications").json()

    assert len(notifications) == 2
    assert "graded with 91" in notifications[-1]["message"]


def test_assignment_gateway_uses_cache_when_service_is_down():
    assignment_app = create_assignment_app(InMemoryAssignmentStore())
    assignment_client = TestClient(assignment_app)

    def fetch_assignment(assignment_id: str) -> dict:
        response = assignment_client.get(f"/assignments/{assignment_id}")
        response.raise_for_status()
        return response.json()

    gateway = AssignmentGateway(fetch_assignment, breaker=CircuitBreaker(fail_max=1, reset_timeout=60))

    cached = gateway.get_assignment("assignment-001")
    assert cached["title"] == "Upload final solution"

    def failing_fetch(_assignment_id: str) -> dict:
        raise RuntimeError("service unavailable")

    gateway._fetch_assignment = failing_fetch

    fallback = gateway.get_assignment("assignment-001")

    assert fallback["assignment_id"] == "assignment-001"


def test_assignment_gateway_returns_503_without_cache():
    gateway = AssignmentGateway(
        lambda _assignment_id: (_ for _ in ()).throw(RuntimeError("service unavailable")),
        breaker=CircuitBreaker(fail_max=1, reset_timeout=60),
    )

    try:
        gateway.get_assignment("missing")
    except HTTPException as error:
        assert error.status_code == 503
    else:
        raise AssertionError("Expected HTTPException")
