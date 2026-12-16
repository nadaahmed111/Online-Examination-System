# Submission Timestamp Migration

Migration: 004_submission_timezone.sql

## Changes
- Converted submitted_at to timestamp with time zone.
- Updated the fresh database schema.
- Preserved the CURRENT_TIMESTAMP default.
- No additional application database permissions required.

## Local verification
- Migration completed successfully on an isolated database.
- Legacy timezone used for testing: Etc/UTC.
- Existing submission timestamp preserved.
- Submission count preserved: 1.
- Application SELECT permission preserved.

## API compatibility
Existing ISO 8601 serialization supports timezone-aware timestamps.

Example:
2026-12-05T16:15:19.404199+00:00

The offset depends on the database session timezone.
The frontend already supports ISO 8601 through JavaScript Date.

## Deployment requirements
- Confirm the historical database session timezone.
- Back up the target database.
- Apply migration once to the existing timezone-naive schema.
- Supply the verified legacy_timezone psql variable.
- Use ON_ERROR_STOP=1.
- Verify existing timestamps, record counts and permissions.

Shared Kubernetes migration and runtime API verification remain pending.
