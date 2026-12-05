BEGIN;

-- Remove the old global exam title restriction
DROP INDEX IF EXISTS unique_exam_title;

-- Allow different instructors to use the same exam title
CREATE UNIQUE INDEX unique_instructor_exam_title
ON exams (instructor_id, title);

-- Prevent duplicate questions within an exam
CREATE UNIQUE INDEX IF NOT EXISTS unique_exam_question
ON questions (exam_id, question_text);

COMMIT;
