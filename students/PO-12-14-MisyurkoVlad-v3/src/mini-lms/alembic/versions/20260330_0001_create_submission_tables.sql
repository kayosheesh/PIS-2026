CREATE TABLE IF NOT EXISTS assignments (
    id INTEGER PRIMARY KEY,
    assignment_id VARCHAR(50) UNIQUE NOT NULL,
    course_id VARCHAR(50) NOT NULL,
    title VARCHAR(255) NOT NULL,
    due_at TIMESTAMP NOT NULL,
    max_file_size_bytes INTEGER NOT NULL,
    is_published BOOLEAN NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS submissions (
    id INTEGER PRIMARY KEY,
    submission_id VARCHAR(80) UNIQUE NOT NULL,
    assignment_id VARCHAR(50) NOT NULL,
    student_id VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL,
    storage_path VARCHAR(255),
    file_name VARCHAR(255),
    file_size_bytes INTEGER,
    created_at TIMESTAMP NOT NULL,
    submitted_at TIMESTAMP,
    grade INTEGER,
    FOREIGN KEY(assignment_id) REFERENCES assignments(assignment_id)
);
