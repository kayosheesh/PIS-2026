"""Command DTO for grading a submission."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GradeSubmissionCommand:
    """Immutable command for assigning a grade."""

    submission_id: str
    grade: int

    def __post_init__(self) -> None:
        if not self.submission_id.strip():
            raise ValueError("submission_id is required")
        if not isinstance(self.grade, int):
            raise ValueError("grade must be an integer")
