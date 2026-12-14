BEGIN;

-- Allow database schema access
GRANT USAGE ON SCHEMA public TO examrush_user;

-- Read permissions
GRANT SELECT ON
    students,
    instructors,
    exams,
    questions,
    exam_attempts,
    submissions,
    answers
TO examrush_user;

-- Exam management
GRANT INSERT, UPDATE ON
    exams,
    questions
TO examrush_user;
-- Allow draft question deletion (Stage 3)
-- Ownership and draft restrictions are enforced by the backend
GRANT DELETE ON questions TO examrush_user;

-- Exam attempts
GRANT INSERT, UPDATE ON
    exam_attempts
TO examrush_user;

-- Student submissions
GRANT INSERT ON
    submissions,
    answers
TO examrush_user;

-- Required sequences
GRANT USAGE ON SEQUENCE
    exams_exam_id_seq,
    questions_question_id_seq,
    exam_attempts_attempt_id_seq,
    submissions_submission_id_seq,
    answers_answer_id_seq
TO examrush_user;

COMMIT;
