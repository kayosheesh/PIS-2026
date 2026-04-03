"""Projection handler syncing submission read model."""

from src.application.query.dto.submission_dto import SubmissionDto
from src.infrastructure.orm.models import AssignmentOrm, SubmissionOrm


class SqlAlchemySubmissionProjection:
    """Builds denormalized submission views from write-side persistence models."""

    def __init__(self, session, read_repository) -> None:
        self._session = session
        self._read_repository = read_repository

    def project(self, event) -> None:
        submission = (
            self._session.query(SubmissionOrm)
            .filter(SubmissionOrm.submission_id == event.submission_id)
            .one_or_none()
        )
        if submission is None:
            return

        assignment = (
            self._session.query(AssignmentOrm)
            .filter(AssignmentOrm.assignment_id == submission.assignment_id)
            .one_or_none()
        )
        self._read_repository.save(self._build_view(submission, assignment))

    def _build_view(self, submission: SubmissionOrm, assignment: AssignmentOrm | None):
        return SubmissionDto(
            submission_id=submission.submission_id,
            assignment_id=submission.assignment_id,
            assignment_title=assignment.title if assignment else "Unknown assignment",
            course_id=assignment.course_id if assignment else "unknown-course",
            student_id=submission.student_id,
            status=submission.status,
            file_name=submission.file_name,
            storage_path=submission.storage_path,
            created_at=submission.created_at,
            submitted_at=submission.submitted_at,
            grade=submission.grade,
        )


class InMemorySubmissionProjection:
    """Keeps in-memory read model synchronized with aggregate repositories."""

    def __init__(self, assignment_repository, submission_repository, read_repository) -> None:
        self._assignment_repository = assignment_repository
        self._submission_repository = submission_repository
        self._read_repository = read_repository

    def project(self, event) -> None:
        submission = self._submission_repository.find_by_id(event.submission_id)
        if submission is None:
            return

        assignment = self._assignment_repository.find_by_id(submission.assignment_id)
        file_reference = submission.file_reference
        self._read_repository.save(
            SubmissionDto(
                submission_id=submission.id,
                assignment_id=submission.assignment_id,
                assignment_title=assignment.title if assignment else "Unknown assignment",
                course_id=assignment.course_id if assignment else "unknown-course",
                student_id=submission.student_id,
                status=submission.status.value,
                file_name=file_reference.original_name if file_reference else None,
                storage_path=file_reference.storage_path if file_reference else None,
                created_at=submission.created_at,
                submitted_at=submission.submitted_at,
                grade=submission.grade,
            )
        )
