"""FastAPI app for Assignment Service."""

from dataclasses import asdict, dataclass

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field


@dataclass
class AssignmentRecord:
    """Assignment owned by assignment bounded context."""

    assignment_id: str
    course_id: str
    title: str
    is_published: bool


class InMemoryAssignmentStore:
    """Database-per-service simulation for assignment service."""

    def __init__(self) -> None:
        self._items = {
            "assignment-001": AssignmentRecord(
                assignment_id="assignment-001",
                course_id="course-001",
                title="Upload final solution",
                is_published=True,
            )
        }

    def create(self, record: AssignmentRecord) -> AssignmentRecord:
        self._items[record.assignment_id] = record
        return record

    def get(self, assignment_id: str) -> AssignmentRecord | None:
        return self._items.get(assignment_id)

    def list_all(self) -> list[AssignmentRecord]:
        return list(self._items.values())


class CreateAssignmentRequest(BaseModel):
    assignment_id: str = Field(..., examples=["assignment-002"])
    course_id: str = Field(..., examples=["course-001"])
    title: str = Field(..., examples=["Essay"])
    is_published: bool = True


def create_app(store: InMemoryAssignmentStore | None = None) -> FastAPI:
    store = store or InMemoryAssignmentStore()
    app = FastAPI(title="Assignment Service", version="0.1.0")

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "assignment-service"}

    @app.get("/assignments")
    def list_assignments():
        return [asdict(item) for item in store.list_all()]

    @app.post("/assignments", status_code=status.HTTP_201_CREATED)
    def create_assignment(payload: CreateAssignmentRequest):
        record = store.create(
            AssignmentRecord(
                assignment_id=payload.assignment_id,
                course_id=payload.course_id,
                title=payload.title,
                is_published=payload.is_published,
            )
        )
        return asdict(record)

    @app.get("/assignments/{assignment_id}")
    def get_assignment(assignment_id: str):
        record = store.get(assignment_id)
        if record is None:
            raise HTTPException(status_code=404, detail="Assignment not found")
        return asdict(record)

    app.state.assignment_store = store
    return app
