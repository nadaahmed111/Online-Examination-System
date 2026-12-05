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
