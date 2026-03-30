"""Handler for grading submission."""

from src.application.command.grade_submission_command import GradeSubmissionCommand


class GradeSubmissionHandler:
    """Loads a submission, grades it and persists changes."""

    def __init__(self, submission_repository, event_publisher) -> None:
        self._submission_repository = submission_repository
        self._event_publisher = event_publisher

    def handle(self, command: GradeSubmissionCommand) -> None:
        """Executes grade command."""
        submission = self._submission_repository.find_by_id(command.submission_id)
        if submission is None:
            raise ValueError("Submission not found")

        submission.grade_submission(command.grade)
        self._submission_repository.save(submission)

        for event in submission.pull_events():
            self._event_publisher.publish(event)
