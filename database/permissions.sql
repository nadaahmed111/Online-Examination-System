-- Runtime grants for the Phase II queries in integration/frontend-backend.
-- Apply as the schema owner after the Stage 1 migrations.
BEGIN;

-- Clear the earlier table-wide proposal before installing the reviewed grants.
REVOKE ALL PRIVILEGES ON TABLE
    public.students, public.instructors, public.exams, public.questions,
    public.exam_attempts, public.submissions, public.answers
    FROM examrush_user;
REVOKE ALL PRIVILEGES ON SEQUENCE
    public.instructors_instructor_id_seq, public.exams_exam_id_seq,
    public.questions_question_id_seq, public.exam_attempts_attempt_id_seq,
    public.submissions_submission_id_seq, public.answers_answer_id_seq
    FROM examrush_user;

GRANT SELECT (student_id, student_name, email, password_hash)
    ON public.students TO examrush_user;
GRANT SELECT (instructor_id, instructor_name, email, password_hash)
    ON public.instructors TO examrush_user;
GRANT SELECT (exam_id, title, description, status, duration_minutes, instructor_id, is_published, required_questions)
    ON public.exams TO examrush_user;
GRANT SELECT (question_id, exam_id, question_text, option_a, option_b, option_c,
              option_d, correct_answer, topic, difficulty, explanation)
    ON public.questions TO examrush_user;
GRANT SELECT (attempt_id, student_id, exam_id, started_at, expires_at, status)
    ON public.exam_attempts TO examrush_user;
GRANT SELECT (submission_id, student_id, exam_id, score, total_questions, submitted_at, attempt_id)
    ON public.submissions TO examrush_user;
GRANT SELECT (answer_id, submission_id, question_id, selected_answer, exam_id)
    ON public.answers TO examrush_user;

GRANT INSERT (title, description, instructor_id, duration_minutes, status, is_published, required_questions),
      UPDATE (status, is_published)
    ON public.exams TO examrush_user;
GRANT INSERT (exam_id, question_text, option_a, option_b, option_c, option_d,
              correct_answer, topic, difficulty, explanation),
      UPDATE (question_text, option_a, option_b, option_c, option_d,
              correct_answer, topic, difficulty, explanation),
      DELETE
    ON public.questions TO examrush_user;
GRANT INSERT (student_id, exam_id, started_at, expires_at, status),
      UPDATE (status)
    ON public.exam_attempts TO examrush_user;
GRANT INSERT (student_id, exam_id, score, total_questions, attempt_id)
    ON public.submissions TO examrush_user;
GRANT INSERT (submission_id, question_id, selected_answer, exam_id)
    ON public.answers TO examrush_user;

GRANT USAGE ON SEQUENCE
    public.exams_exam_id_seq, public.questions_question_id_seq,
    public.exam_attempts_attempt_id_seq, public.submissions_submission_id_seq,
    public.answers_answer_id_seq TO examrush_user;

COMMIT;
