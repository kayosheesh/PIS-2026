"""SQLAlchemy-backed assignment repository."""

from sqlalchemy.orm import Session

from src.application.port.outbound.assignment_repository import AssignmentRepository
from src.domain.entities.assignment import Assignment
from src.domain.value_objects.deadline import Deadline
from src.infrastructure.orm.models import AssignmentOrm


class SqlAlchemyAssignmentRepository(AssignmentRepository):
    """Loads assignments from relational database."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def find_by_id(self, assignment_id: str):
        model = (
            self._session.query(AssignmentOrm)
            .filter(AssignmentOrm.assignment_id == assignment_id)
            .one_or_none()
        )
        if model is None:
            return None

        assignment = Assignment(
            assignment_id=model.assignment_id,
            course_id=model.course_id,
            title=model.title,
            deadline=Deadline(model.due_at),
            max_file_size_bytes=model.max_file_size_bytes,
        )
        if model.is_published:
            assignment.publish()
        return assignment
