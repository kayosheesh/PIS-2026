"""Application service for submission workflows."""

from datetime import datetime

from src.application.port.inbound.get_submission_use_case import GetSubmissionUseCase
from src.application.port.inbound.submit_solution_use_case import (
    SubmitSolutionCommand,
    SubmitSolutionUseCase,
)
from src.domain.models.submission import Submission
from src.domain.value_objects.file_reference import FileReference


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
        """Executes submission use-case through domain rules."""
        assignment = self._assignment_repository.find_by_id(command.assignment_id)
        if assignment is None:
            raise ValueError("Assignment not found")

        file_path = self._file_storage.save_submission_file(command.file_name)
        file_reference = FileReference(
            storage_path=file_path,
            original_name=command.file_name,
            size_bytes=1024,
        )
        submission = Submission(
            submission_id=f"sub-{command.student_id}-{command.assignment_id}",
            assignment_id=command.assignment_id,
            student_id=command.student_id,
            file_reference=file_reference,
        )
        submitted_at = datetime.now()
        assignment.ensure_accepts_submission(file_reference, submitted_at)
        submission.submit(submitted_at)

        self._submission_repository.save(submission)
        self._notification_service.notify_teacher(command.assignment_id, submission.id)
        return submission.id

    def get_submission(self, submission_id: str):
        """Loads a submission through repository port."""
        return self._submission_repository.find_by_id(submission_id)
