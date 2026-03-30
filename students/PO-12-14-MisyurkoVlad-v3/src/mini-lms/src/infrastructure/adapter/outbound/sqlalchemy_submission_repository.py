"""SQLAlchemy-backed submission repository."""

from src.application.port.outbound.submission_repository import SubmissionRepository
from src.domain.models.submission import Submission
from src.domain.value_objects.file_reference import FileReference
from src.domain.value_objects.submission_status import SubmissionStatus
from src.infrastructure.orm.models import SubmissionOrm


class SqlAlchemySubmissionRepository(SubmissionRepository):
    """Persists submission aggregate through SQLAlchemy."""

    def __init__(self, session) -> None:
        self._session = session

    def save(self, submission) -> None:
        model = (
            self._session.query(SubmissionOrm)
            .filter(SubmissionOrm.submission_id == submission.id)
            .one_or_none()
        )
        if model is None:
            model = SubmissionOrm(
                submission_id=submission.id,
                assignment_id=submission.assignment_id,
                student_id=submission.student_id,
                created_at=submission.created_at,
            )
            self._session.add(model)

        file_reference = submission.file_reference
        model.assignment_id = submission.assignment_id
        model.student_id = submission.student_id
        model.status = submission.status.value
        model.storage_path = file_reference.storage_path if file_reference else None
        model.file_name = file_reference.original_name if file_reference else None
        model.file_size_bytes = file_reference.size_bytes if file_reference else None
        model.created_at = submission.created_at
        model.submitted_at = submission.submitted_at
        model.grade = submission.grade
        self._session.commit()

    def find_by_id(self, submission_id: str):
        model = (
            self._session.query(SubmissionOrm)
            .filter(SubmissionOrm.submission_id == submission_id)
            .one_or_none()
        )
        return self._to_domain(model)

    def find_by_student_id(self, student_id: str):
        models = (
            self._session.query(SubmissionOrm)
            .filter(SubmissionOrm.student_id == student_id)
            .order_by(SubmissionOrm.created_at.asc())
            .all()
        )
        return [self._to_domain(model) for model in models if model is not None]

    def _to_domain(self, model: SubmissionOrm | None):
        if model is None:
            return None

        file_reference = None
        if model.storage_path and model.file_name and model.file_size_bytes:
            file_reference = FileReference(
                storage_path=model.storage_path,
                original_name=model.file_name,
                size_bytes=model.file_size_bytes,
            )

        submission = Submission(
            submission_id=model.submission_id,
            assignment_id=model.assignment_id,
            student_id=model.student_id,
            file_reference=file_reference,
        )
        submission.pull_events()
        submission.created_at = model.created_at
        submission.status = SubmissionStatus(model.status)
        submission.submitted_at = model.submitted_at
        submission.grade = model.grade
        return submission
