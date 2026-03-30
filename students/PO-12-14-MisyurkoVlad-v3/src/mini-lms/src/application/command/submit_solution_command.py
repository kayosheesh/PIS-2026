"""Command DTO for submitting a solution."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SubmitSolutionCommand:
    """Immutable command for creating and submitting a solution."""

    assignment_id: str
    student_id: str
    file_name: str

    def __post_init__(self) -> None:
        if not self.assignment_id.strip():
            raise ValueError("assignment_id is required")
        if not self.student_id.strip():
            raise ValueError("student_id is required")
        if not self.file_name.strip():
            raise ValueError("file_name is required")
