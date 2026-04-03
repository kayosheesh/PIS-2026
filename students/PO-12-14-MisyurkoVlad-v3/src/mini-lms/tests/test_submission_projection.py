from datetime import datetime

from src.application.query.dto.submission_dto import SubmissionDto
from src.domain.entities.assignment import Assignment
from src.domain.models.submission import Submission
from src.domain.value_objects.deadline import Deadline
from src.domain.value_objects.file_reference import FileReference
from src.infrastructure.adapter.outbound.in_memory_assignment_repository import (
    InMemoryAssignmentRepository,
)
from src.infrastructure.adapter.outbound.in_memory_submission_read_repository import (
    InMemorySubmissionReadRepository,
)
from src.infrastructure.adapter.outbound.in_memory_submission_repository import (
    InMemorySubmissionRepository,
)
from src.infrastructure.cqrs.projection.submission_projection import (
    InMemorySubmissionProjection,
)


def create_assignment() -> Assignment:
    assignment = Assignment(
        assignment_id="assignment-001",
        course_id="course-001",
        title="CQRS Lab",
        deadline=Deadline(datetime(2026, 4, 30, 23, 59, 59)),
        max_file_size_bytes=10_000_000,
    )
    assignment.publish()
    return assignment


def create_submission() -> Submission:
    submission = Submission(
        submission_id="sub-001",
        assignment_id="assignment-001",
        student_id="student-001",
        file_reference=FileReference(
            storage_path="storage/submissions/sub-001.zip",
            original_name="sub-001.zip",
            size_bytes=1024,
        ),
    )
    submission.submit(datetime.now())
    return submission


def test_in_memory_projection_creates_denormalized_view():
    assignment_repository = InMemoryAssignmentRepository()
    assignment_repository._assignments["assignment-001"] = create_assignment()
    submission_repository = InMemorySubmissionRepository()
    read_repository = InMemorySubmissionReadRepository()
    projection = InMemorySubmissionProjection(
        assignment_repository=assignment_repository,
        submission_repository=submission_repository,
        read_repository=read_repository,
    )

    submission = create_submission()
    events = submission.pull_events()
    submission_repository.save(submission)

    for event in events:
        projection.project(event)

    item = read_repository.get_by_id("sub-001")

    assert isinstance(item, SubmissionDto)
    assert item.assignment_title == "CQRS Lab"
    assert item.course_id == "course-001"
    assert item.status == "SUBMITTED"
    assert item.file_name == "sub-001.zip"


def test_in_memory_projection_updates_grade_after_event():
    assignment_repository = InMemoryAssignmentRepository()
    assignment_repository._assignments["assignment-001"] = create_assignment()
    submission_repository = InMemorySubmissionRepository()
    read_repository = InMemorySubmissionReadRepository()
    projection = InMemorySubmissionProjection(
        assignment_repository=assignment_repository,
        submission_repository=submission_repository,
        read_repository=read_repository,
    )

    submission = create_submission()
    submission.pull_events()
    submission_repository.save(submission)
    projection.project(type("Event", (), {"submission_id": submission.id})())

    submission.grade_submission(95)
    grade_events = submission.pull_events()
    submission_repository.save(submission)

    for event in grade_events:
        projection.project(event)

    item = read_repository.get_by_id("sub-001")

    assert item.status == "GRADED"
    assert item.grade == 95
