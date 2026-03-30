"""Application facade for submission CQRS handlers."""


class SubmissionService:
    """Facade delegating commands and queries to dedicated handlers."""

    def __init__(
        self,
        submit_solution_handler,
        replace_submission_file_handler,
        grade_submission_handler,
        get_submission_by_id_handler,
        list_submissions_by_student_handler,
    ) -> None:
        self._submit_solution_handler = submit_solution_handler
        self._replace_submission_file_handler = replace_submission_file_handler
        self._grade_submission_handler = grade_submission_handler
        self._get_submission_by_id_handler = get_submission_by_id_handler
        self._list_submissions_by_student_handler = list_submissions_by_student_handler

    def submit_solution(self, command) -> str:
        """Delegates create/submit command."""
        return self._submit_solution_handler.handle(command)

    def replace_submission_file(self, command) -> None:
        """Delegates draft file replacement command."""
        self._replace_submission_file_handler.handle(command)

    def grade_submission(self, command) -> None:
        """Delegates grading command."""
        self._grade_submission_handler.handle(command)

    def get_submission_by_id(self, query):
        """Delegates single-item read query."""
        return self._get_submission_by_id_handler.handle(query)

    def list_submissions_by_student(self, query):
        """Delegates list read query."""
        return self._list_submissions_by_student_handler.handle(query)
