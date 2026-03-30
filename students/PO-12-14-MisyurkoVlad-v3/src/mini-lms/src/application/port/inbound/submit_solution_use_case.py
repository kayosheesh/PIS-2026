"""Inbound port for submitting solutions."""

from abc import ABC, abstractmethod


class SubmitSolutionCommand:
    """DTO for solution submission."""

    def __init__(self, assignment_id: str, student_id: str, file_name: str) -> None:
        self.assignment_id = assignment_id
        self.student_id = student_id
        self.file_name = file_name


class SubmitSolutionUseCase(ABC):
    """Primary port for solution submission use-case."""

    @abstractmethod
    def submit_solution(self, command: SubmitSolutionCommand) -> str:
        """Accepts a command and returns created submission id."""
