-- ExamRush - Data Persistence Verification
-- Read-only query for a dedicated test submission.
-- Required psql variable: submission_id

\set ON_ERROR_STOP on

BEGIN READ ONLY;

SET LOCAL TIME ZONE 'UTC';

SELECT
    s.student_id,
    s.student_name,
    e.exam_id,
    e.title AS exam_title,
    ea.attempt_id,
    ea.status AS attempt_status,
    sub.submission_id,
    sub.score,
    sub.total_questions,
    sub.submitted_at,
    a.answer_id,
    q.question_id,
    a.selected_answer
FROM public.submissions AS sub

JOIN public.students AS s
    ON sub.student_id = s.student_id

JOIN public.exams AS e
    ON sub.exam_id = e.exam_id

LEFT JOIN public.exam_attempts AS ea
    ON sub.attempt_id = ea.attempt_id
    AND sub.student_id = ea.student_id
    AND sub.exam_id = ea.exam_id

LEFT JOIN public.answers AS a
    ON sub.submission_id = a.submission_id
    AND sub.exam_id = a.exam_id

LEFT JOIN public.questions AS q
    ON a.question_id = q.question_id
    AND a.exam_id = q.exam_id

WHERE sub.submission_id = :'submission_id'::integer

ORDER BY q.question_id, a.answer_id;

COMMIT;
