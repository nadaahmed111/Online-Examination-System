# ExamRush - Database Development

## 1. Overview

The database was extended using PostgreSQL 18
to support instructor accounts, student authentication,
dynamic exams, exam attempts, and automatic grading.

Development and testing were performed on Ubuntu
using Docker and PostgreSQL.

## 2. Database Tables

The updated database contains seven tables:

- students: Student information and login credentials.
- instructors: Instructor information and credentials.
- exams: Exam details, instructor, duration and status.
- questions: MCQ questions, options and correct answers.
- exam_attempts: Student attempts and examination timing.
- submissions: Student grades and submitted exams.
- answers: Individual student answers.

## 3. Database Improvements

- Added instructor accounts.
- Extended student accounts with email and password hash.
- Linked examinations to instructors.
- Added exam duration and publication status.
- Added question topics, difficulty and explanations.
- Added examination attempt tracking.
- Added primary keys, foreign keys and constraints.
- Added indexes to support database queries.
- Prevented duplicate attempts and submissions.
- Ensured answers belong to the correct examination.
- Allowed different instructors to use the same exam title.

## 4. Database Files

- database/schema.sql: Updated database structure.
- database/seed.sql: Normal initialization without test data.
- database/test_seed.sql: Optional synthetic test data.
- database/migrations/001_extend_schema.sql:
  Extends the original database structure.
- database/migrations/002_update_exam_indexes.sql:
  Updates examination uniqueness rules.

## 5. Initialization Plan

For a new database:

1. Execute schema.sql using PostgreSQL 18 psql.
2. Execute seed.sql.
3. Execute test_seed.sql only when test data is needed.

For an existing Phase I database:

1. Back up the database.
2. Review existing records.
3. Execute migration 001.
4. Execute migration 002.
5. Verify existing records and constraints.

Do not execute the migrations on a database already
initialized with the updated schema.

## 6. Testing Results

| Test | Result |
| --- | --- |
| Fresh database initialization | PASS |
| Creation of seven tables | PASS |
| Normal initialization without sample data | PASS |
| Synthetic data initialization | PASS |
| Repeated seed execution | PASS |
| Invalid exam duration rejection | PASS |
| Invalid exam status rejection | PASS |
| Duplicate attempt prevention | PASS |
| Duplicate submission prevention | PASS |
| Duplicate answer prevention | PASS |
| Foreign key validation | PASS |
| Cross-exam answer rejection | PASS |
| Legacy migration test | PASS |

## 7. Synthetic Dataset

- 1 test instructor
- 1000 synthetic students
- 5 draft examinations
- 50 MCQ questions
- 30-minute examination duration

Repeated seed execution did not duplicate records.

## 8. Legacy Data Preservation

Both migrations were tested on a separate database
containing the original schema and synthetic records.

The following records were preserved:

- 1000 students
- 5 examinations
- 50 questions
- 1 submission
- 1 answer

The original student grade and selected answer
were preserved successfully.

## 9. Current Limitations

- Authentication is not implemented yet.
- Test credentials are not valid login credentials.
- Legacy students require account provisioning.
- Legacy exams without an instructor or duration
  must not be available for new student attempts.
- Server-side timing and grading logic are pending.
- Production migration requires team coordination
  and a database backup.

## 10. Next Stage

Authentication and Authorization:

- Student login
- Instructor login
- Password hashing
- Session management
- Role-based access control
- Logout
- Security coordination

## 11. Development Information

Role: Backend and Database Developer
Branch: feature/backend
Database: PostgreSQL 18
Environment: Ubuntu and Docker

