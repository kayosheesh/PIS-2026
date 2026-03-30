"""Read DTO for submission queries."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class SubmissionDto:
    """Flattened read model for submission data."""

    submission_id: str
    assignment_id: str
    student_id: str
    status: str
    file_name: str | None
    storage_path: str | None
    submitted_at: datetime | None
    grade: int | None
