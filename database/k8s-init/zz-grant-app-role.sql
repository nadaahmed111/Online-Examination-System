-- Supports the prototype counts and the implemented authentication and
-- results routes. Apply as the schema owner after the Stage 1 migrations.
BEGIN;

-- Replace the original table-wide reads on existing deployments.
REVOKE SELECT ON TABLE public.students, public.exams, public.questions FROM examrush_user;

GRANT SELECT (student_id, student_name, email, password_hash)
    ON public.students TO examrush_user;
GRANT SELECT (instructor_id, instructor_name, email, password_hash)
    ON public.instructors TO examrush_user;
GRANT SELECT (exam_id, title, status, duration_minutes, instructor_id)
    ON public.exams TO examrush_user;
GRANT SELECT (question_id)
    ON public.questions TO examrush_user;
GRANT SELECT (submission_id, student_id, exam_id, score, total_questions, submitted_at)
    ON public.submissions TO examrush_user;

COMMIT;
