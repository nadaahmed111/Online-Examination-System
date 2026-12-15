# ExamRush - Integration Testing Methodology

## 1. Objective

The objective of integration testing is to verify that
the application components communicate correctly and
that the complete examination workflow functions
as expected.

The testing focuses on integration between:

- Frontend
- Flask backend
- PostgreSQL database
- Authentication and session management
- Examination workflow
- Data persistence

## 2. Deployment Models

Integration testing will be performed on:

- Native VM Deployment
- Docker Compose Deployment
- Kubernetes Deployment

Hybrid Deployment is excluded from the current
testing phase.

## 3. Testing Prerequisites

Before executing integration tests:

- Confirm that the application is running.
- Confirm that PostgreSQL is accessible.
- Confirm that the database schema is initialized.
- Obtain the application endpoint.
- Confirm the deployed application version.
- Prepare a dedicated test student account.
- Prepare a dedicated test instructor account.
- Prepare a published test examination.
- Prepare questions with known expected answers.
- Confirm that the test student has no previous
  attempt or submission for the selected exam.
- Obtain approval to execute tests.

Only dedicated test data should be used.

## 4. Application and Database Connectivity

Endpoint:

GET /

Expected results:

- HTTP status code: 200
- Application status: Running
- Database status: Connected
- Student count is correct.
- Examination count is correct.
- Question count is correct.

The returned counts should be compared with
the actual test database records.

## 5. Authentication Testing

### 5.1 CSRF Token

Endpoint:

GET /csrf-token

Expected results:

- HTTP status code: 200
- A valid CSRF token is returned.
- Session cookies are maintained.

### 5.2 Student Login

Endpoint:

POST /login

Required fields:

- email
- password
- role

Expected results:

- HTTP status code: 200
- Login successful message.
- User role is student.
- An authenticated session is established.

A valid CSRF token must accompany protected
POST requests.

Obtain a fresh CSRF token after successful login
because the application clears the previous session.

### 5.3 Instructor Login

Endpoint:

POST /login

Expected results:

- HTTP status code: 200
- Login successful message.
- User role is instructor.

Use a separate session for each test account.

### 5.4 Profile Verification

Endpoint:

GET /profile

Expected results:

- HTTP status code: 200
- Correct username.
- Correct user role.

## 6. Student Examination Workflow

### 6.1 Retrieve Available Examinations

Endpoint:

GET /student/exams

Expected results:

- HTTP status code: 200
- Published examinations are returned.
- The dedicated test examination is available.
- Previously submitted examinations are excluded.

### 6.2 Start Examination

Endpoint:

POST /student/exams/{exam_id}/start

Expected results:

- HTTP status code: 201
- A new attempt ID is returned.
- Start time is recorded.
- Expiration time is recorded.
- Attempt status is in_progress in the database.

Starting the same active attempt again should
return HTTP 200 and the existing attempt ID.

### 6.3 Retrieve Examination Questions

Endpoint:

GET /student/exams/{exam_id}/questions

Expected results:

- HTTP status code: 200
- Correct examination ID.
- Correct attempt ID.
- Examination questions are returned.
- Answer options are returned.
- Correct answers are not exposed.

### 6.4 Submit Examination

Endpoint:

POST /student/exams/{exam_id}/submit

The request contains an answers object mapping
question IDs to selected answer options.

Expected results:

- HTTP status code: 201
- A submission ID is returned.
- The calculated score is correct.
- The total number of questions is correct.
- The calculated percentage is correct.

The expected score must be determined independently
using the dedicated test examination answer key.

### 6.5 Retrieve Examination History

Endpoint:

GET /student/history

Expected results:

- HTTP status code: 200
- The completed attempt is returned.
- Attempt status is submitted.
- Score matches the submission response.
- Total questions match the examination.
- Submission timestamp is recorded.

## 7. Database Integration Verification

After successful examination submission, verify
the following PostgreSQL tables:

### exam_attempts

- Correct attempt ID.
- Correct student ID.
- Correct examination ID.
- Attempt status is submitted.

### submissions

- Correct submission ID.
- Correct student ID.
- Correct examination ID.
- Correct attempt ID.
- Correct score.
- Correct total questions.
- Submission timestamp exists.

### answers

- Submitted answers are stored.
- Question IDs are correct.
- Selected answers match the submitted answers.
- All answers belong to the correct submission.

Use the following read-only SQL script:

tests/persistence/persistence-check.sql

The submission ID returned by the application
will be used for database verification.

## 8. Logout Testing

Endpoint:

POST /logout

Expected results:

- HTTP status code: 200
- Logout successful message.
- The authenticated session is cleared.

A subsequent profile request should return
HTTP status code 401.

## 9. Data Persistence Integration

After verifying a successful submission:

1. Export the dedicated submission records.
2. Validate that the exported records are complete.
3. Perform an approved deployment restart.
4. Wait until the application becomes available.
5. Retrieve the same submission records.
6. Compare the before and after records.
7. Log in again and verify examination history.

The stored examination results must remain
unchanged after the restart.

Refer to:

tests/persistence/persistence-methodology.md

## 10. Testing Tools

- curl: HTTP requests and response validation.
- Python: JSON response validation.
- PostgreSQL client: Database verification.
- diff: Comparison of exported database records.
- Browser: Manual frontend workflow verification.

## 11. Testing Conditions

- Use the same application version across deployments.
- Use equivalent database schemas and test data.
- Use dedicated test accounts and examinations.
- Use fresh test attempts for repeated executions.
- Preserve session cookies during each workflow.
- Use valid CSRF tokens.
- Use HTTPS when required by cookie settings.
- Do not expose passwords or session cookies.
- Record actual HTTP status codes.
- Record expected and actual examination scores.
- Record database verification results.
- Repeat tests at least three times per deployment.
- Restore the test environment after testing.

## 12. Test Result Classification

PASS:

The actual result matches the expected result,
and the required database records are correct.

FAIL:

The actual result differs from the expected result,
or the database records are missing or incorrect.

BLOCKED:

Testing cannot proceed because a required service,
endpoint, account, examination, or permission
is unavailable.

## 13. Results Documentation

For each integration test, record:

- Deployment model
- Application version
- Test case ID
- Test date
- Endpoint
- HTTP method
- Expected result
- Actual result
- HTTP status code
- Database verification result
- PASS, FAIL, or BLOCKED
- Additional observations

## 14. Current Status

The integration testing methodology is based on
the reviewed backend-exam-workflow branch.

The final deployment version must be confirmed
before executing the tests.

The complete frontend workflow also requires
separate browser-based verification.

Actual integration testing remains pending until
the deployment environments and dedicated test
accounts are available.

Hybrid Deployment remains outside the scope
of the current testing phase.
