"""Handler for replacing submission file."""

from src.application.command.replace_submission_file_command import (
    ReplaceSubmissionFileCommand,
)
from src.domain.value_objects.file_reference import FileReference


class ReplaceSubmissionFileHandler:
    """Replaces file of an existing draft submission."""

    def __init__(self, submission_repository, file_storage, event_publisher) -> None:
        self._submission_repository = submission_repository
        self._file_storage = file_storage
        self._event_publisher = event_publisher

    def handle(self, command: ReplaceSubmissionFileCommand) -> None:
        """Executes replace-file command."""
        submission = self._submission_repository.find_by_id(command.submission_id)
        if submission is None:
            raise ValueError("Submission not found")

        file_path = self._file_storage.save_submission_file(command.file_name)
        file_reference = FileReference(
            storage_path=file_path,
            original_name=command.file_name,
            size_bytes=1024,
        )
        submission.replace_file(file_reference)
        self._submission_repository.save(submission)

        for event in submission.pull_events():
            self._event_publisher.publish(event)
