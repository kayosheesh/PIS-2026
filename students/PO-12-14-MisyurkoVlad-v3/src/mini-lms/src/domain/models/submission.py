"""Submission domain model."""


class Submission:
    """Represents a student's submission."""

    def __init__(
        self,
        submission_id: str,
        assignment_id: str,
        student_id: str,
        file_path: str | None = None,
        status: str = "DRAFT",
    ) -> None:
        self.id = submission_id
        self.assignment_id = assignment_id
        self.student_id = student_id
        self.file_path = file_path
        self.status = status

    def mark_submitted(self) -> None:
        """Transition submission into submitted state."""
        self.status = "SUBMITTED"
