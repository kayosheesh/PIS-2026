"""Deadline value object."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Deadline:
    """Immutable assignment deadline."""

    due_at: datetime

    def __post_init__(self) -> None:
        if not isinstance(self.due_at, datetime):
            raise ValueError("Deadline must be a datetime value")

    def is_expired(self, current_time: datetime) -> bool:
        """Returns True when current time is past the deadline."""
        return current_time > self.due_at
