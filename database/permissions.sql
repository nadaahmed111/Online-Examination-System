BEGIN;

-- Allow database schema access
GRANT USAGE ON SCHEMA public TO examrush_app;

-- Read permissions
GRANT SELECT ON
    students,
    instructors,
    exams,
    questions,
    exam_attempts,
    submissions,
    answers
TO examrush_app;

-- Exam management
GRANT INSERT, UPDATE ON
    exams,
    questions
TO examrush_app;
-- Allow draft question deletion (Stage 3)
-- Ownership and draft restrictions are enforced by the backend
GRANT DELETE ON questions TO examrush_app;

-- Exam attempts
GRANT INSERT, UPDATE ON
    exam_attempts
TO examrush_app;

-- Student submissions
GRANT INSERT ON
    submissions,
    answers
TO examrush_app;

-- Required sequences
GRANT USAGE ON SEQUENCE
    exams_exam_id_seq,
    questions_question_id_seq,
    exam_attempts_attempt_id_seq,
    submissions_submission_id_seq,
    answers_answer_id_seq
TO examrush_app;

COMMIT;
