"""FastAPI controller for submission service."""

from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Annotated

from src.application.command.grade_submission_command import GradeSubmissionCommand
from src.application.command.replace_submission_file_command import (
    ReplaceSubmissionFileCommand,
)
from src.application.command.submit_solution_command import SubmitSolutionCommand
from src.application.query.get_submission_by_id_query import GetSubmissionByIdQuery
from src.application.query.list_submissions_by_student_query import (
    ListSubmissionsByStudentQuery,
)
from src.infrastructure.config.dependency_injection import get_submission_service


router = APIRouter(prefix="/api", tags=["Submissions"])


class SubmitSolutionRequest(BaseModel):
    assignment_id: str = Field(..., examples=["assignment-001"])
    student_id: str = Field(..., examples=["student-001"])
    file_name: str = Field(..., examples=["solution.zip"])


class ReplaceFileRequest(BaseModel):
    file_name: str = Field(..., examples=["solution-v2.zip"])


class GradeSubmissionRequest(BaseModel):
    grade: int = Field(..., ge=0, le=100, examples=[95])


ServiceDep = Annotated[object, Depends(get_submission_service)]


@router.get("/health", tags=["Infra"])
def healthcheck() -> dict:
    """Basic health endpoint for infrastructure layer."""
    return {"status": "ok"}


@router.post("/submissions", status_code=status.HTTP_201_CREATED)
def submit_solution(payload: SubmitSolutionRequest, service: ServiceDep):
    """Creates and submits a new solution."""
    submission_id = service.submit_solution(
        SubmitSolutionCommand(
            assignment_id=payload.assignment_id,
            student_id=payload.student_id,
            file_name=payload.file_name,
        )
    )
    return {"submission_id": submission_id}


@router.post("/submissions/{submission_id}/replace-file", status_code=status.HTTP_200_OK)
def replace_submission_file(submission_id: str, payload: ReplaceFileRequest, service: ServiceDep):
    """Replaces draft submission file."""
    try:
        service.replace_submission_file(
            ReplaceSubmissionFileCommand(
                submission_id=submission_id,
                file_name=payload.file_name,
            )
        )
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return {"status": "updated"}


@router.post("/submissions/{submission_id}/grade", status_code=status.HTTP_200_OK)
def grade_submission(submission_id: str, payload: GradeSubmissionRequest, service: ServiceDep):
    """Assigns a grade to an existing submission."""
    try:
        service.grade_submission(
            GradeSubmissionCommand(submission_id=submission_id, grade=payload.grade)
        )
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return {"status": "graded"}


@router.get("/submissions/{submission_id}")
def get_submission(submission_id: str, service: ServiceDep):
    """Returns a single submission read model."""
    try:
        dto = service.get_submission_by_id(GetSubmissionByIdQuery(submission_id=submission_id))
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return dto


@router.get("/students/{student_id}/submissions")
def list_submissions_by_student(student_id: str, service: ServiceDep):
    """Returns all submissions of a student."""
    return service.list_submissions_by_student(
        ListSubmissionsByStudentQuery(student_id=student_id)
    )


def create_app() -> FastAPI:
    """Builds FastAPI application with submission routes."""
    app = FastAPI(title="Mini-LMS Submission Service", version="0.1.0")
    app.include_router(router)
    return app
