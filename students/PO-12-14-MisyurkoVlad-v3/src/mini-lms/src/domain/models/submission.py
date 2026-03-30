"""Submission aggregate root."""

from datetime import datetime

from src.domain.events.submission_events import (
    DomainEvent,
    SubmissionCreatedEvent,
    SubmissionFileReplacedEvent,
    SubmissionGradedEvent,
    SubmissionSubmittedEvent,
)
from src.domain.exceptions.domain_exceptions import (
    SubmissionStateError,
    SubmissionValidationError,
)
from src.domain.value_objects.file_reference import FileReference
from src.domain.value_objects.submission_status import SubmissionStatus


class Submission:
    """Aggregate root controlling submission lifecycle."""

    def __init__(
        self,
        submission_id: str,
        assignment_id: str,
        student_id: str,
        file_reference: FileReference | None = None,
    ) -> None:
        if not submission_id or not assignment_id or not student_id:
            raise SubmissionValidationError("Submission identifiers cannot be empty")

        created_at = datetime.now()
        self.id = submission_id
        self.assignment_id = assignment_id
        self.student_id = student_id
        self.file_reference = file_reference
        self.status = SubmissionStatus.DRAFT
        self.created_at = created_at
        self.submitted_at: datetime | None = None
        self.grade: int | None = None
        self._events: list[DomainEvent] = [
            SubmissionCreatedEvent(
                submission_id=self.id,
                assignment_id=self.assignment_id,
                student_id=self.student_id,
                occurred_at=created_at,
            )
        ]

    def replace_file(self, file_reference: FileReference) -> None:
        """Replaces attached file while draft is still editable."""
        if self.status != SubmissionStatus.DRAFT:
            raise SubmissionStateError("Only draft submission can replace attached file")

        self.file_reference = file_reference
        self._events.append(
            SubmissionFileReplacedEvent(
                submission_id=self.id,
                new_file_name=file_reference.original_name,
                occurred_at=datetime.now(),
            )
        )

    def submit(self, submitted_at: datetime) -> None:
        """Marks draft as submitted if invariants are satisfied."""
        if self.status != SubmissionStatus.DRAFT:
            raise SubmissionStateError("Only draft submission can be submitted")
        if self.file_reference is None:
            raise SubmissionValidationError("Submission must contain a file before submit")
        if submitted_at < self.created_at:
            raise SubmissionValidationError("Submission time cannot be earlier than creation time")

        self.status = SubmissionStatus.SUBMITTED
        self.submitted_at = submitted_at
        self._events.append(
            SubmissionSubmittedEvent(
                submission_id=self.id,
                assignment_id=self.assignment_id,
                occurred_at=submitted_at,
            )
        )

    def grade_submission(self, grade: int) -> None:
        """Assigns grade to submitted work."""
        if self.status != SubmissionStatus.SUBMITTED:
            raise SubmissionStateError("Only submitted work can be graded")
        if not 0 <= grade <= 100:
            raise SubmissionValidationError("Grade must be in range 0..100")

        self.grade = grade
        self.status = SubmissionStatus.GRADED
        self._events.append(
            SubmissionGradedEvent(
                submission_id=self.id,
                grade=grade,
                occurred_at=datetime.now(),
            )
        )

    def pull_events(self) -> list[DomainEvent]:
        """Returns and clears accumulated domain events."""
        events = list(self._events)
        self._events.clear()
        return events
