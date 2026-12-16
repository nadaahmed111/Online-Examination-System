# Realistic Demo Data — Backend Verification

**Date:** December 16, 2026  
**Branch:** feature/backend-demo-data  
**Environment:** Isolated local Docker deployment  
**Database:** examrush_demo_test

## Implementation

The demo data was generated through the supported application APIs using authenticated instructor and student sessions with CSRF protection.

## Generated Activity

- Six new exams across six university subjects.
- Two draft, two published, and two closed exams.
- Sixty MCQ questions with varied answer positions.
- Four completed student attempts and submissions.
- Forty recorded student answers.
- Automatically calculated passing and failing grades.

## Local Verification

All demo workflow checks passed, including authentication, exam creation, publishing, student submissions, automatic grading, instructor analytics, available exams, and student history.

| Entity | Before | After |
|---|---:|---:|
| Students | 1000 | 1000 |
| Instructors | 2 | 2 |
| Exams | 5 | 11 |
| Questions | 50 | 110 |
| Submissions | 0 | 4 |

Final attempt count: 4. Final answer count: 40.

## Data Protection

No direct SQL inserts were used to generate demo activity. Existing accounts and passwords were not modified by the script. No application schema or security permission changes were introduced by this task.

Testing was performed on an isolated database copy prepared with the existing migration and permission files.

## Deployment Notes

Script: database/scripts/generate_demo_data.py

The current script targets the local application at http://127.0.0.1:8092. It requires explicit confirmation and prompts securely for the demo account password.

Do not rerun the script after partial execution without reviewing existing activity.

Shared Kubernetes execution requires Nada's approval, an approved application endpoint, backup verification, and coordination with Khadija to prevent duplicate activity.

Shared deployment and frontend verification remain pending.
