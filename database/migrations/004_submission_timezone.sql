BEGIN;

SELECT set_config(
    'oes.legacy_submission_timezone',
    :'legacy_timezone',
    true
);

ALTER TABLE public.submissions
ALTER COLUMN submitted_at
TYPE timestamp with time zone
USING (
    submitted_at AT TIME ZONE
    current_setting('oes.legacy_submission_timezone')
);

ALTER TABLE public.submissions
ALTER COLUMN submitted_at
SET DEFAULT CURRENT_TIMESTAMP;

COMMIT;
