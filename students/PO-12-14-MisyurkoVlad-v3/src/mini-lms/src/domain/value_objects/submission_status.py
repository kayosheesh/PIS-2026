"""Submission status value object."""

from enum import Enum


class SubmissionStatus(str, Enum):
    """Allowed lifecycle states for a submission."""

    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    GRADED = "GRADED"
