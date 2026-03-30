"""Application service for submission workflows."""

from src.application.port.inbound.get_submission_use_case import GetSubmissionUseCase
from src.application.port.inbound.submit_solution_use_case import (
    SubmitSolutionCommand,
    SubmitSolutionUseCase,
)
from src.domain.models.submission import Submission


class SubmissionService(SubmitSolutionUseCase, GetSubmissionUseCase):
    """Coordinates submission use-cases through ports."""

    def __init__(
        self,
        submission_repository,
        assignment_repository,
        file_storage,
        notification_service,
    ) -> None:
        self._submission_repository = submission_repository
        self._assignment_repository = assignment_repository
        self._file_storage = file_storage
        self._notification_service = notification_service

    def submit_solution(self, command: SubmitSolutionCommand) -> str:
        """Minimal example of orchestration for lab-02."""
        assignment = self._assignment_repository.find_by_id(command.assignment_id)
        if assignment is None:
            raise ValueError("Assignment not found")

        file_path = self._file_storage.save_submission_file(command.file_name)
        submission = Submission(
            submission_id=f"sub-{command.student_id}-{command.assignment_id}",
            assignment_id=command.assignment_id,
            student_id=command.student_id,
            file_path=file_path,
        )
        submission.mark_submitted()

        self._submission_repository.save(submission)
        self._notification_service.notify_teacher(command.assignment_id, submission.id)
        return submission.id

    def get_submission(self, submission_id: str):
        """Loads a submission through repository port."""
        return self._submission_repository.find_by_id(submission_id)
