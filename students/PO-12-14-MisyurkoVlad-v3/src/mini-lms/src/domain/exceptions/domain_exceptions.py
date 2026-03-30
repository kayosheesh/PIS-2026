"""Specific domain exceptions."""

from src.domain.exceptions.domain_exception import DomainException


class CourseStateError(DomainException):
    """Raised when a course lifecycle transition is invalid."""


class AssignmentStateError(DomainException):
    """Raised when assignment state forbids requested action."""


class StudentEnrollmentError(DomainException):
    """Raised when a student enrollment rule is violated."""


class SubmissionStateError(DomainException):
    """Raised when submission state transition is invalid."""


class SubmissionValidationError(DomainException):
    """Raised when submission data violates invariants."""
