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
| questions | SELECT, INSERT, UPDATE |
| exam_attempts | SELECT, INSERT, UPDATE |
| submissions | SELECT, INSERT |
| answers | SELECT, INSERT |

Required sequence usage is granted. DELETE and administrative permissions are not granted.

The examrush_app permission role must exist before applying the script.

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
