# ExamRush – Backend and Database Development

**Developer:** Haneen Khamis  
**Role:** Backend and Database Developer  
**Course:** CET322 – Cloud Computing  
**Branch:** `feature/backend`  
**Date:** December 5, 2026

## 1. Objective

The objective of this stage is to extend the existing PostgreSQL database to support instructor accounts, student authentication, exam management, and future backend functionality.

The existing database structure and records must be preserved during development.

## 2. GitHub and Development Environment

The following setup steps were completed:

- Connected the Ubuntu VM to GitHub using GitHub CLI.
- Cloned the ExamRush repository.
- Created the `feature/backend` branch.
- Pushed the branch to GitHub.
- Reviewed the existing project structure.

## 3. Existing Database Review

The original database contains five tables:

| Table | Purpose |
|---|---|
| students | Stores student information. |
| exams | Stores examination information. |
| questions | Stores MCQ questions and correct answers. |
| submissions | Stores student grades and submissions. |
| answers | Stores individual student answers. |

The existing seed file was also initially reviewed. It contains synthetic student data, sample exams, and questions for testing.

## 4. Database Migration

A migration directory and an initial SQL migration file were created:

`database/migrations/001_extend_schema.sql`

The migration approach was selected to extend the existing database without deleting existing tables or records.

### 4.1 Instructor Accounts

A new `instructors` table was defined with the following fields:

- instructor_id
- instructor_name
- email
- password_hash
- department
- created_at

The instructor ID is the primary key, and the email must be unique.

### 4.2 Student Authentication

The existing `students` table was extended in the migration script with:

- email
- password_hash

These fields are temporarily nullable to preserve compatibility with existing student records.

### 4.3 Exam Management

The following fields were added to the exam migration:

- instructor_id: Links an exam to its instructor.
- duration_minutes: Defines the examination duration.
- status: Defines the current examination state.

The supported examination states are:

- Draft
- Published
- Closed

The migration also includes an update statement to preserve the publication status of existing examinations.

### 4.4 Question Information

The following fields were added to the question migration:

- topic
- difficulty
- explanation

These fields will support question management, student performance analysis, and future AI integration.

The supported difficulty levels are easy, medium, and hard.

## 5. Current Progress

- [x] GitHub repository setup.
- [x] Backend branch creation.
- [x] Initial database schema review.
- [x] Initial seed data review.
- [x] Migration directory creation.
- [x] Instructor table definition.
- [x] Student authentication fields.
- [x] Exam management fields.
- [x] Question information fields.
- [ ] Exam attempts and timing.
- [ ] Submission relationships.
- [ ] Additional database constraints.
- [ ] Migration completion and testing.
- [ ] Update database initialization files.
- [ ] Authentication implementation.

## 6. Next Steps

The next step is to create the exam attempts table to support examination timing and track student attempts.

After that, submission relationships and database constraints will be updated.

Authentication and security requirements will be coordinated with the security team member.

## 7. Current Status

The database migration is currently under development.

The SQL changes have been written to the migration file but have not yet been executed or tested against PostgreSQL.

No existing database records or Docker persistent volumes have been deleted or modified.
## 8. Backend Development Update - December 12, 2026

**Current branch:** `feature/backend-exams`

This update supersedes the initial development status described in the previous sections.

### Stage 1 - Database Development

- Completed database schema extensions and migrations.
- Added instructor accounts and student authentication fields.
- Added examination attempts and server-side timing.
- Defined database relationships and constraints.
- Separated synthetic test data from normal initialization.
- Verified database connectivity and restricted permissions.

### Stage 2 - Authentication and Authorization

- Implemented student and instructor login.
- Implemented secure password hashing and logout.
- Implemented role-based access control.
- Restricted instructors to their own examinations and results.
- Restricted students to their own results and examination history.
- Implemented configurable database connections.

### Stage 3 - Instructor Functionality

- Dynamic examination creation.
- Draft examination management.
- Question creation, editing and deletion.
- MCQ options and correct answer management.
- Examination duration configuration.
- Examination publishing and closing.
- Student submission retrieval.
- Individual grades and answers retrieval.
- Average grades and pass rate calculations.
- Question and topic performance analysis.
- CSV grade export.

### Stage 4 - Student Functionality

- Retrieve available published examinations.
- Start examination attempts.
- Enforce server-side examination timing.
- Validate submitted answers.
- Automatically calculate MCQ grades.
- Store submissions and individual answers.
- Prevent duplicate submissions.
- Retrieve examination results and history.
- Restrict correct answer exposure during active examinations.

### Stage 5 - Integration and Testing

The following backend controls were implemented:

- Parameterized SQL queries.
- Server-side input validation.
- Database transactions for examination submissions.
- Role and ownership verification.
- CSRF protection using Flask-WTF.
- Structured error responses.

### Local Verification Results

| Test | Result |
|---|---|
| Database connectivity | PASS |
| Student and instructor authentication | PASS |
| Role-based authorization | PASS |
| Instructor ownership restrictions | PASS |
| Student results isolation | PASS |
| Examination creation and publishing | PASS |
| Examination submission | PASS |
| Automatic grading | PASS |
| Individual answer storage | PASS |
| Duplicate concurrent submissions | PASS |
| Two simultaneous student submissions | PASS |
| Examination analytics | PASS |
| Question and topic performance | PASS |
| CSV grade export | PASS |
| CSRF protection | PASS |
| Restricted database permissions | PASS |
| Temporary test data cleanup | PASS |

### Final Local Testing Environment

- Application container: examrush-backend-secure
- Application image: examrush-backend-secure:latest
- Application port: 8086
- Database container: examrush-db-test
- Database name: examrush_fresh
- Runtime database user: examrush_user

### Dataset Verification

After removing temporary examination testing records:

| Table | Record count |
|---|---:|
| Students | 1000 |
| Exams | 5 |
| Questions | 50 |

Existing persistent volumes were preserved.

### Remaining Integration Tasks

- Connect backend routes to Khadija's frontend templates.
- Integrate CSRF tokens into frontend requests.
- Coordinate final database permissions with Moaz.
- Verify deployment configuration with Omar.
- Test the integrated Kubernetes application with Nada.
- Verify session behavior across application replicas.
- Perform final security scans and deployment testing.
- Coordinate future AI integration requirements.

### Current Status

Core backend and database functionality has been implemented and locally tested.

Final frontend integration, shared deployment verification and security review are pending team coordination.
