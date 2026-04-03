-- Indexes and sample EXPLAIN queries for the Submission read model.

CREATE INDEX IF NOT EXISTS ix_submission_views_student_created
    ON submission_views (student_id, created_at);

CREATE INDEX IF NOT EXISTS ix_submission_views_status_submitted
    ON submission_views (status, submitted_at);

EXPLAIN
SELECT
    submission_id,
    assignment_title,
    status,
    grade,
    submitted_at
FROM submission_views
WHERE student_id = 'student-001'
ORDER BY created_at;
