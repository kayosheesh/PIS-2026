"""Simple inbound adapter example."""

from src.application.port.inbound.submit_solution_use_case import SubmitSolutionCommand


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
