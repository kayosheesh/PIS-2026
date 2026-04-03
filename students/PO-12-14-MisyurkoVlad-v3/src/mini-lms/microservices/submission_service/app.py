"""FastAPI app for Submission Service."""

from dataclasses import asdict, dataclass

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from microservices.shared.circuit_breaker import CircuitBreaker
from microservices.shared.events import SubmissionGraded, SubmissionSubmitted


@dataclass
class SubmissionRecord:
    """Submission owned by submission bounded context."""

    submission_id: str
    assignment_id: str
    student_id: str
    status: str
    grade: int | None
    assignment_title: str


class InMemorySubmissionStore:
    """Independent persistence for submission service."""

    def __init__(self) -> None:
        self._items: dict[str, SubmissionRecord] = {}

    def save(self, record: SubmissionRecord) -> SubmissionRecord:
        self._items[record.submission_id] = record
        return record

    def get(self, submission_id: str) -> SubmissionRecord | None:
        return self._items.get(submission_id)

    def list_all(self) -> list[SubmissionRecord]:
        return list(self._items.values())


class AssignmentGateway:
    """HTTP-like gateway to Assignment Service with cache fallback."""

    def __init__(self, fetch_assignment, breaker: CircuitBreaker | None = None) -> None:
        self._fetch_assignment = fetch_assignment
        self._breaker = breaker or CircuitBreaker()
        self._cache: dict[str, dict] = {}

    def get_assignment(self, assignment_id: str) -> dict:
        def load():
            assignment = self._fetch_assignment(assignment_id)
            self._cache[assignment_id] = assignment
            return assignment

        def fallback():
            cached = self._cache.get(assignment_id)
            if cached is None:
                raise HTTPException(status_code=503, detail="Assignment Service unavailable")
            return cached

        return self._breaker.call(load, fallback=fallback)


class SubmitSolutionRequest(BaseModel):
    assignment_id: str = Field(..., examples=["assignment-001"])
    student_id: str = Field(..., examples=["student-001"])


class GradeSubmissionRequest(BaseModel):
    grade: int = Field(..., ge=0, le=100, examples=[90])


def create_app(
    store: InMemorySubmissionStore | None = None,
    assignment_gateway: AssignmentGateway | None = None,
    event_bus=None,
) -> FastAPI:
    store = store or InMemorySubmissionStore()
    assignment_gateway = assignment_gateway or AssignmentGateway(
        lambda assignment_id: {
            "assignment_id": assignment_id,
            "course_id": "course-001",
            "title": "Upload final solution",
            "is_published": True,
        }
    )
    app = FastAPI(title="Submission Service", version="0.1.0")

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "submission-service"}

    @app.get("/submissions")
    def list_submissions():
        return [asdict(item) for item in store.list_all()]

    @app.post("/submissions", status_code=status.HTTP_201_CREATED)
    def create_submission(payload: SubmitSolutionRequest):
        assignment = assignment_gateway.get_assignment(payload.assignment_id)
        if not assignment["is_published"]:
            raise HTTPException(status_code=400, detail="Assignment is not published")

        submission_id = f"sub-{payload.student_id}-{payload.assignment_id}"
        record = store.save(
            SubmissionRecord(
                submission_id=submission_id,
                assignment_id=payload.assignment_id,
                student_id=payload.student_id,
                status="SUBMITTED",
                grade=None,
                assignment_title=assignment["title"],
            )
        )
        if event_bus is not None:
            event_bus.publish(
                SubmissionSubmitted(
                    submission_id=record.submission_id,
                    assignment_id=record.assignment_id,
                    student_id=record.student_id,
                    assignment_title=record.assignment_title,
                )
            )
        return asdict(record)

    @app.post("/submissions/{submission_id}/grade")
    def grade_submission(submission_id: str, payload: GradeSubmissionRequest):
        record = store.get(submission_id)
        if record is None:
            raise HTTPException(status_code=404, detail="Submission not found")

        record.status = "GRADED"
        record.grade = payload.grade
        store.save(record)

        if event_bus is not None:
            event_bus.publish(
                SubmissionGraded(
                    submission_id=record.submission_id,
                    assignment_id=record.assignment_id,
                    student_id=record.student_id,
                    grade=payload.grade,
                )
            )
        return asdict(record)

    @app.get("/submissions/{submission_id}")
    def get_submission(submission_id: str):
        record = store.get(submission_id)
        if record is None:
            raise HTTPException(status_code=404, detail="Submission not found")
        return asdict(record)

    app.state.submission_store = store
    app.state.assignment_gateway = assignment_gateway
    return app
