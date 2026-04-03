"""Cross-service integration events."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SubmissionSubmitted:
    """Published when a student submits a solution."""

    submission_id: str
    assignment_id: str
    student_id: str
    assignment_title: str


@dataclass(frozen=True)
class SubmissionGraded:
    """Published when a submission gets graded."""

    submission_id: str
    assignment_id: str
    student_id: str
    grade: int
