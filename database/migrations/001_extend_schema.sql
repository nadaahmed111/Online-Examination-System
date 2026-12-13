BEGIN;

-- 1. Create instructors table
CREATE TABLE instructors (
    instructor_id SERIAL PRIMARY KEY,
    instructor_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    department VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Extend student accounts
ALTER TABLE students
ADD COLUMN email VARCHAR(255) UNIQUE,
ADD COLUMN password_hash TEXT;
-- 3. Extend exams table
ALTER TABLE exams
ADD COLUMN instructor_id INTEGER
    REFERENCES instructors(instructor_id),
ADD COLUMN duration_minutes INTEGER
    CHECK (duration_minutes > 0),
ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'draft'
    CHECK (status IN ('draft', 'published', 'closed'));

-- Preserve existing exam publication status
UPDATE exams
SET status = CASE
    WHEN is_published = TRUE THEN 'published'
    ELSE 'draft'
END;
-- 4. Extend questions table
ALTER TABLE questions
ADD COLUMN topic VARCHAR(100),
ADD COLUMN difficulty VARCHAR(20)
    CHECK (difficulty IN ('easy', 'medium', 'hard')),
ADD COLUMN explanation TEXT;
-- 5. Create exam attempts table
CREATE TABLE exam_attempts (
    attempt_id SERIAL PRIMARY KEY,
    student_id VARCHAR(20) NOT NULL
        REFERENCES students(student_id),
    exam_id INTEGER NOT NULL
        REFERENCES exams(exam_id),
    started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMPTZ NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'in_progress'
        CHECK (status IN ('in_progress', 'submitted', 'expired')),
    CHECK (expires_at > started_at),
    UNIQUE (student_id, exam_id)
);
-- 6. Extend submissions table
ALTER TABLE exam_attempts
ADD CONSTRAINT unique_attempt_identity
    UNIQUE (attempt_id, student_id, exam_id);

ALTER TABLE submissions
ADD COLUMN attempt_id INTEGER UNIQUE,
ADD CONSTRAINT fk_submission_attempt
    FOREIGN KEY (attempt_id, student_id, exam_id)
    REFERENCES exam_attempts
        (attempt_id, student_id, exam_id);
-- 7. Add database indexes
CREATE INDEX idx_exams_instructor
ON exams(instructor_id);

CREATE INDEX idx_exams_status
ON exams(status);

CREATE INDEX idx_questions_exam
ON questions(exam_id);

CREATE INDEX idx_submissions_exam
ON submissions(exam_id);

CREATE INDEX idx_answers_question
ON answers(question_id);

-- 8. Ensure answers belong to the correct exam
ALTER TABLE submissions
ADD CONSTRAINT unique_submission_exam
    UNIQUE (submission_id, exam_id);

ALTER TABLE questions
ADD CONSTRAINT unique_question_exam
    UNIQUE (question_id, exam_id);

ALTER TABLE answers
ADD COLUMN exam_id INTEGER;

-- Preserve existing answers
UPDATE answers AS a
SET exam_id = s.exam_id
FROM submissions AS s
WHERE a.submission_id = s.submission_id;

ALTER TABLE answers
ALTER COLUMN exam_id SET NOT NULL;

ALTER TABLE answers
ADD CONSTRAINT fk_answer_submission_exam
    FOREIGN KEY (submission_id, exam_id)
    REFERENCES submissions(submission_id, exam_id),
ADD CONSTRAINT fk_answer_question_exam
    FOREIGN KEY (question_id, exam_id)
    REFERENCES questions(question_id, exam_id);

-- 9. Ensure consistent exam publication status
UPDATE exams
SET is_published = (status = 'published');

ALTER TABLE exams
ALTER COLUMN is_published SET NOT NULL;

ALTER TABLE exams
ADD CONSTRAINT check_exam_publication_status
CHECK (is_published = (status = 'published'));

-- 10. Complete the migration
COMMIT;
