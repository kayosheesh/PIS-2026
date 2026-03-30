"""In-memory assignment repository adapter."""

from src.application.port.outbound.assignment_repository import AssignmentRepository
from src.domain.models.assignment import Assignment


class InMemoryAssignmentRepository(AssignmentRepository):
    """Provides a hardcoded assignment for architecture demo."""

    def __init__(self) -> None:
        self._assignments = {
            "assignment-001": Assignment(
                assignment_id="assignment-001",
                course_id="course-001",
                title="Upload final solution",
                deadline="2026-04-30T23:59:59",
            )
        }

    def find_by_id(self, assignment_id: str):
        return self._assignments.get(assignment_id)
