"""Query DTO for listing student submissions."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ListSubmissionsByStudentQuery:
    """Immutable query for student submission list."""

    student_id: str

    def __post_init__(self) -> None:
        if not self.student_id.strip():
            raise ValueError("student_id is required")
