BEGIN;

ALTER TABLE public.exams
ADD COLUMN IF NOT EXISTS required_questions INTEGER
CHECK (required_questions > 0);

GRANT SELECT (required_questions),
      INSERT (required_questions)
ON public.exams TO examrush_user;

COMMIT;
