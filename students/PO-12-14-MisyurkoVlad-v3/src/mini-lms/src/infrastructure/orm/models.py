"""SQLAlchemy ORM models for Mini-LMS."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Base ORM model."""


class AssignmentOrm(Base):
    """Persistence model for assignments."""

    __tablename__ = "assignments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    assignment_id: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    course_id: Mapped[str] = mapped_column(String(50))
    title: Mapped[str] = mapped_column(String(255))
    due_at: Mapped[datetime] = mapped_column(DateTime)
    max_file_size_bytes: Mapped[int] = mapped_column(Integer)
    is_published: Mapped[bool] = mapped_column(default=False)

    submissions: Mapped[list["SubmissionOrm"]] = relationship(back_populates="assignment")


class SubmissionOrm(Base):
    """Persistence model for submission aggregate."""

    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    submission_id: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    assignment_id: Mapped[str] = mapped_column(
        ForeignKey("assignments.assignment_id"),
        index=True,
    )
    student_id: Mapped[str] = mapped_column(String(50), index=True)
    status: Mapped[str] = mapped_column(String(20))
    storage_path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    file_size_bytes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    grade: Mapped[int | None] = mapped_column(Integer, nullable=True)

    assignment: Mapped[AssignmentOrm] = relationship(back_populates="submissions")


class SubmissionViewOrm(Base):
    """Denormalized read model optimized for queries."""

    __tablename__ = "submission_views"
    __table_args__ = (
        Index("ix_submission_views_student_created", "student_id", "created_at"),
        Index("ix_submission_views_status_submitted", "status", "submitted_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    submission_id: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    assignment_id: Mapped[str] = mapped_column(String(50), index=True)
    assignment_title: Mapped[str] = mapped_column(String(255))
    course_id: Mapped[str] = mapped_column(String(50), index=True)
    student_id: Mapped[str] = mapped_column(String(50), index=True)
    status: Mapped[str] = mapped_column(String(20), index=True)
    file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    storage_path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    grade: Mapped[int | None] = mapped_column(Integer, nullable=True)
