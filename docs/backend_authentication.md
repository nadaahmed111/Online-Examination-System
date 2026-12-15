# Stage 2 – Backend Authentication and Database Permissions

## Implemented Features

- Student and instructor login.
- Logout and session management.
- Secure password hashing.
- Role-based access control.
- Instructor exam and results ownership.
- Student results ownership.
- Configurable database connection.

## Environment Variables

| Variable | Purpose |
|---|---|
| DB_HOST | Database hostname |
| DB_PORT | Database port |
| DB_NAME | Database name |
| DB_USER | Database username |
| DB_PASSWORD | Database password |
| SECRET_KEY | Flask session signing key |
| COOKIE_SECURE | Secure cookie configuration |

SECRET_KEY must be provided before application startup and shared consistently across application replicas. COOKIE_SECURE should be true in HTTPS environments.

## Test Accounts

Test account setup script:

`database/scripts/setup_test_accounts.py`

Requirements:

- Initialize a dedicated test database.
- Load test_seed.sql.
- Set ALLOW_TEST_ACCOUNTS=true.
- Set TEST_ACCOUNT_PASSWORD.
- Provide database credentials with account provisioning permissions.

Available test accounts:

- student1@test.invalid
- student2@test.invalid
- instructor1@test.invalid
- instructor2@test.invalid

## Proposed Database Permissions

Permissions are defined in `database/permissions.sql`.

| Table | Permissions |
|---|---|
| students | SELECT |
| instructors | SELECT |
| exams | SELECT, INSERT, UPDATE |
| questions | SELECT, INSERT, UPDATE, DELETE |
| exam_attempts | SELECT, INSERT, UPDATE |
| submissions | SELECT, INSERT |
| answers | SELECT, INSERT |

Required sequence usage is granted. DELETE is granted
only on questions. Administrative permissions are not granted.
Question deletion is restricted by backend ownership
and draft status checks.

The examrush_user permission role must exist before applying the script.

## Local Testing Results

- Database connection: Passed.
- Student and instructor login: Passed.
- Invalid password rejection: Passed.
- Logout: Passed.
- Role-based access control: Passed.
- Results ownership: Passed.
- Restricted database connection: Passed.
- SELECT and UPDATE operations: Passed.
- Attempt and submission INSERT operations: Passed.
- Unauthorized administrative operations: Denied.

## Remaining Integration Tasks

- Confirm final database permissions with Moaz.
- Align environment variables with Omar.
- Verify shared deployment with Nada and Moaz.
- Refine column-level permissions alongside exam creation and automatic grading development.

All reported tests were performed locally. No shared Kubernetes database permissions were modified.

## Final Local Verification - December 6, 2026

Testing environment:

- Application container: examrush-backend-final
- Application port: 8082
- Database: examrush_fresh
- Database user: examrush_backend
- Database host: examrush-db-test

| Test | Result |
|---|---|
| Application and database connection | PASS - HTTP 200 |
| Password hash verification | PASS |
| Student 1 login | PASS - HTTP 200 |
| Student 2 login | PASS - HTTP 200 |
| Instructor 1 login | PASS - HTTP 200 |
| Instructor 2 login | PASS - HTTP 200 |
| Unauthenticated access | PASS - HTTP 401 |
| Student accessing instructor endpoints | PASS - HTTP 403 |
| Instructor accessing student endpoints | PASS - HTTP 403 |
| Student results isolation | PASS |
| Instructor exams and results isolation | PASS |
| Student logout | PASS |
| Instructor logout | PASS |
| Access after logout | PASS - HTTP 401 |
| Restricted table permissions | PASS |
| Required sequence permissions | PASS |
| Administrative privileges | Denied as expected |
| Schema creation privileges | Denied as expected |

## Deployment Configuration Review

The original database environment variables from Omar's
configuration have been preserved in app.py.

The following items require team coordination:

- Provide SECRET_KEY consistently across application replicas.
- Configure COOKIE_SECURE according to HTTP or HTTPS usage.
- Separate the application database user from the database administrator.
- Agree on the final restricted database role name.
- Support optional synthetic data initialization.
- Review CSRF protection and session security.
- Verify authentication across shared deployment environments.

The backend uses examrush_user in the latest local testing.
The permissions.sql script targets examrush_user.
Shared deployment configurations must use the same role
after team review and approval.

Exam creation, exam submission and automatic grading
will be implemented and tested in the next development stage.

No shared deployment configurations were modified during
this verification.
## Security Update - December 12, 2026

### CSRF Protection

CSRF protection was implemented using Flask-WTF to protect state-changing requests.

- Global CSRF protection using CSRFProtect.
- GET /csrf-token endpoint for token generation.
- JSON error responses for failed CSRF validation.
- Cache-Control: no-store for token responses.
- Token refresh after successful login.
- Protection for POST, PUT, PATCH and DELETE requests.

### Local Security Testing

Testing environment:

- Application container: examrush-backend-secure
- Application port: 8086
- Database: examrush_fresh
- Database user: examrush_user
- Database host: examrush-db-test

| Test | Result |
|---|---|
| Missing CSRF token | PASS - HTTP 400 |
| Invalid CSRF token | PASS - HTTP 400 |
| Instructor login with valid token | PASS |
| Student login with valid token | PASS |
| Exam creation without token | Rejected |
| Exam creation with valid token | PASS |
| Question creation | PASS |
| Exam publishing | PASS |
| Student exam start | PASS |
| Submission without token | Rejected |
| Submission with valid token | PASS |
| Automatic grading | PASS |
| Answer storage | PASS |
| Logout without token | Rejected |
| Logout with valid token | PASS |
| Access after logout | PASS - HTTP 401 |

### Updated Local Database Permissions

The following table-level permissions were verified locally:

| Table | Permissions |
|---|---|
| students | SELECT |
| instructors | SELECT |
| exams | SELECT, INSERT, UPDATE |
| questions | SELECT, INSERT, UPDATE, DELETE |
| exam_attempts | SELECT, INSERT, UPDATE |
| submissions | SELECT, INSERT |
| answers | SELECT, INSERT |

Question deletion is restricted by backend authorization and draft exam validation.

The application database user has no superuser, database creation, role creation or public schema creation privileges.

Required sequence usage was verified. Instructor sequence usage is not granted.

These results describe the current local runtime permissions and supersede the earlier proposed permissions for local testing. Final shared grants require coordination with Moaz.

### Frontend Integration Requirements

- Retrieve a CSRF token before login.
- Include the token in the X-CSRFToken header for state-changing API requests.
- Preserve session cookies.
- Retrieve a fresh token after successful login.
- Include CSRF protection in logout requests.
- Handle HTTP 400, 401 and 403 responses.

### Remaining Security Tasks

- Review final database grants with Moaz.
- Review column-level permissions.
- Integrate CSRF protection with Khadija's frontend.
- Verify authentication and security across deployed replicas.
- Test HTTPS cookie configuration.
- Rescan the final application image and dependencies.

All tests reported above were performed locally. Shared Kubernetes security verification is still pending.

Temporary CSRF test records were removed successfully. The original dataset counts were preserved: 1,000 students, 5 exams and 50 questions.

## Database Configuration Alignment - December 14, 2026

- Standardized the application database role to examrush_user.
- Updated database/permissions.sql and authentication documentation.
- Applied and verified the required permissions on examrush_test.
- Prepared two student and two instructor test accounts.
- Started a separate integration backend on port 8088.
- Preserved the existing backend on port 8087.

### Local Verification Results

| Test | Result |
|---|---|
| Database connection | PASS |
| Restricted database role | PASS |
| SELECT permissions | PASS |
| INSERT permissions check | PASS |
| UPDATE permissions | PASS |
| Question DELETE permission | PASS |
| Unauthorized student deletion | PASS - Denied |
| Instructor login | PASS - HTTP 200 |
| Student login and profile | PASS - HTTP 200 |
| Exam creation | PASS - HTTP 201 |
| Temporary exam cleanup | PASS |

All tests were performed locally on examrush_test.
The existing examrush_fresh database was not modified
during this configuration alignment.

Pending team coordination:
- Moaz: Review and approve the updated database grants.
- Omar: Apply the approved configuration to the shared deployment
  and prepare the dedicated integration test database.
- Khadija: Perform final frontend integration testing.

## Final Database Permissions - December 14, 2026

The runtime database role is examrush_user.

The reviewed column-level permissions from PR #13
(commit b0517ce) are adopted for Phase II.

The database/permissions.sql file matches the reviewed
Kubernetes grants for deployment compatibility.

### Local Verification

- Database backup and restore completed successfully.
- Preserved 1000 students, 6 exams and 51 questions.
- Applied reviewed permissions to a disposable restored database.
- Applied reviewed permissions to examrush_test.
- Backend health check returned HTTP 200.
- All five database environment variables verified.
- Student login, profile and results verified.
- Exam deletion, student insertion, score modification
  and schema creation privileges are denied.

### Migration Procedure

1. Pause application writes.
2. Back up the database and verify the backup by restoring it.
3. Ensure the restricted runtime role exists and has database
   connection and schema usage privileges.
4. Check the existing schema version.
5. For the original Phase I schema, apply migrations
   001_extend_schema.sql and 002_update_exam_indexes.sql in order.
6. Skip migrations already included in the current schema.
7. Apply database/permissions.sql as the schema owner
   with ON_ERROR_STOP enabled.
8. Verify permissions, database connectivity and row counts.
9. Restart the application and test both user roles.

### Remaining Integration Checks

- Native PostgreSQL verification.
- Shared two-VM Docker deployment verification.
- Two-node Kubernetes verification.
- Final integrated frontend and backend workflow testing.
- Consolidate duplicate permission files after team integration.
