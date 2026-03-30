"""Command DTO for replacing submission file."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ReplaceSubmissionFileCommand:
    """Immutable command for replacing draft submission file."""

    submission_id: str
    file_name: str

    def __post_init__(self) -> None:
        if not self.submission_id.strip():
            raise ValueError("submission_id is required")
        if not self.file_name.strip():
            raise ValueError("file_name is required")
