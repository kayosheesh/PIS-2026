"""In-memory assignment repository adapter."""

from datetime import datetime

from src.application.port.outbound.assignment_repository import AssignmentRepository
from src.domain.entities.assignment import Assignment
from src.domain.value_objects.deadline import Deadline


class InMemoryAssignmentRepository(AssignmentRepository):
    """Provides a hardcoded assignment for architecture demo."""

    def __init__(self) -> None:
        self._assignments = {
            "assignment-001": Assignment(
                assignment_id="assignment-001",
                course_id="course-001",
                title="Upload final solution",
                deadline=Deadline(datetime(2026, 4, 30, 23, 59, 59)),
            )
        }
        self._assignments["assignment-001"].publish()

    def find_by_id(self, assignment_id: str):
        return self._assignments.get(assignment_id)
