"""Domain events for submission aggregate."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class DomainEvent:
    """Base domain event."""

    occurred_at: datetime


@dataclass(frozen=True)
class SubmissionCreatedEvent(DomainEvent):
    """Raised when a submission draft is created."""

    submission_id: str
    assignment_id: str
    student_id: str


@dataclass(frozen=True)
class SubmissionSubmittedEvent(DomainEvent):
    """Raised when a draft becomes submitted."""

    submission_id: str
    assignment_id: str


@dataclass(frozen=True)
class SubmissionFileReplacedEvent(DomainEvent):
    """Raised when a draft file is replaced."""

    submission_id: str
    new_file_name: str


@dataclass(frozen=True)
class SubmissionGradedEvent(DomainEvent):
    """Raised when a submission gets a grade."""

    submission_id: str
    grade: int
