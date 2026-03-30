"""Query DTO for loading submission by id."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GetSubmissionByIdQuery:
    """Immutable query for single submission lookup."""

    submission_id: str

    def __post_init__(self) -> None:
        if not self.submission_id.strip():
            raise ValueError("submission_id is required")
