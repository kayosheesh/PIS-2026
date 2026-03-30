"""Simple inbound adapter example."""

from src.application.command.submit_solution_command import SubmitSolutionCommand
from src.application.query.get_submission_by_id_query import GetSubmissionByIdQuery


class SubmissionController:
    """HTTP-like controller that delegates to the use-case."""

    def __init__(self, submit_solution_use_case) -> None:
        self._submit_solution_use_case = submit_solution_use_case

    def submit(self, payload: dict) -> dict:
        """Accepts request payload and returns response payload."""
        command = SubmitSolutionCommand(
            assignment_id=payload["assignment_id"],
            student_id=payload["student_id"],
            file_name=payload["file_name"],
        )
        submission_id = self._submit_solution_use_case.submit_solution(command)
        return {"submission_id": submission_id}

    def get_submission(self, submission_id: str) -> dict:
        """Loads submission read model through query facade."""
        dto = self._submit_solution_use_case.get_submission_by_id(
            GetSubmissionByIdQuery(submission_id=submission_id)
        )
        return {
            "submission_id": dto.submission_id,
            "assignment_id": dto.assignment_id,
            "student_id": dto.student_id,
            "status": dto.status,
            "file_name": dto.file_name,
            "grade": dto.grade,
        }
