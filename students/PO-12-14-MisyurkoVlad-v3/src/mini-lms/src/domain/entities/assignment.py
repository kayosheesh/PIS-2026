"""Assignment entity."""

from datetime import datetime

from src.domain.exceptions.domain_exceptions import AssignmentStateError
from src.domain.value_objects.file_reference import FileReference
from src.domain.value_objects.deadline import Deadline


class Assignment:
    """Entity representing an assignment inside a course."""

    def __init__(
        self,
        assignment_id: str,
        course_id: str,
        title: str,
        deadline: Deadline,
        max_file_size_bytes: int = 10_000_000,
    ) -> None:
        if not assignment_id:
            raise ValueError("Assignment id cannot be empty")
        if not course_id:
            raise ValueError("Course id cannot be empty")
        if not title:
            raise ValueError("Assignment title cannot be empty")
        if max_file_size_bytes <= 0:
            raise ValueError("Max file size must be positive")
        self.id = assignment_id
        self.course_id = course_id
        self.title = title
        self.deadline = deadline
        self.max_file_size_bytes = max_file_size_bytes
        self.is_published = False

    def publish(self) -> None:
        """Makes assignment available for submission."""
        if self.is_published:
            raise AssignmentStateError("Assignment is already published")
        self.is_published = True

    def allows_file_size(self, size_bytes: int) -> bool:
        """Checks file size against assignment policy."""
        return 0 < size_bytes <= self.max_file_size_bytes

    def ensure_accepts_submission(
        self,
        file_reference: FileReference,
        submitted_at: datetime,
    ) -> None:
        """Validates assignment invariants for a new submission."""
        if not self.is_published:
            raise AssignmentStateError("Assignment must be published before submission")
        if self.deadline.is_expired(submitted_at):
            raise AssignmentStateError("Assignment deadline has already passed")
        if not self.allows_file_size(file_reference.size_bytes):
            raise AssignmentStateError("Submission file exceeds assignment size limit")

    def __eq__(self, other) -> bool:
        return isinstance(other, Assignment) and self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
