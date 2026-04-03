"""SQLAlchemy-backed repository for submission read model."""

from src.application.port.outbound.submission_read_repository import (
    SubmissionReadRepository,
)
from src.application.query.dto.submission_dto import SubmissionDto
from src.infrastructure.orm.models import SubmissionViewOrm


class SqlAlchemySubmissionReadRepository(SubmissionReadRepository):
    """Persists and loads flattened submission projections."""

    def __init__(self, session) -> None:
        self._session = session

    def save(self, submission_view: SubmissionDto) -> None:
        model = (
            self._session.query(SubmissionViewOrm)
            .filter(SubmissionViewOrm.submission_id == submission_view.submission_id)
            .one_or_none()
        )
        if model is None:
            model = SubmissionViewOrm(submission_id=submission_view.submission_id)
            self._session.add(model)

        model.assignment_id = submission_view.assignment_id
        model.assignment_title = submission_view.assignment_title
        model.course_id = submission_view.course_id
        model.student_id = submission_view.student_id
        model.status = submission_view.status
        model.file_name = submission_view.file_name
        model.storage_path = submission_view.storage_path
        model.created_at = submission_view.created_at
        model.submitted_at = submission_view.submitted_at
        model.grade = submission_view.grade
        self._session.commit()

    def get_by_id(self, submission_id: str):
        model = (
            self._session.query(SubmissionViewOrm)
            .filter(SubmissionViewOrm.submission_id == submission_id)
            .one_or_none()
        )
        return self._to_dto(model)

    def list_by_student_id(self, student_id: str):
        models = (
            self._session.query(SubmissionViewOrm)
            .filter(SubmissionViewOrm.student_id == student_id)
            .order_by(SubmissionViewOrm.created_at.asc())
            .all()
        )
        return [self._to_dto(model) for model in models]

    def _to_dto(self, model: SubmissionViewOrm | None):
        if model is None:
            return None

        return SubmissionDto(
            submission_id=model.submission_id,
            assignment_id=model.assignment_id,
            assignment_title=model.assignment_title,
            course_id=model.course_id,
            student_id=model.student_id,
            status=model.status,
            file_name=model.file_name,
            storage_path=model.storage_path,
            created_at=model.created_at,
            submitted_at=model.submitted_at,
            grade=model.grade,
        )
