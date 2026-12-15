# Kubernetes Demo Account Provisioning

## Changes
- Added setup_k8s_demo_accounts.py.
- Preserved the original test account setup script.
- Restricted provisioning to the approved examrush_db test environment.
- No changes to application database permissions.
- Limited required question count to integers between 1 and 200.

## Required environment variables
- ALLOW_TEST_ACCOUNTS=true
- ALLOW_K8S_DEMO_ACCOUNTS=true
- CONFIRM_K8S_TEST_DATABASE=examrush_db
- DB_NAME=examrush_db
- DB_HOST, DB_PORT, DB_USER, DB_PASSWORD
- TEST_ACCOUNT_PASSWORD (minimum 12 characters)

## Demo accounts
- student1@test.invalid
- student2@test.invalid
- instructor1@test.invalid
- instructor2@test.invalid

## Local verification
- Four demo accounts provisioned successfully.
- All four passwords stored using scrypt hashes.
- Existing student and exam counts preserved.
- All nine question count condition tests passed.

## Deployment requirements
- Confirm the Kubernetes database is a dedicated test environment.
- Verify that the targeted records are synthetic accounts.
- Back up the database before provisioning.
- Use an approved administrative account and secure secret injection.
- Do not grant additional permissions to examrush_user.
- Coordinate execution with Moaz.
- Verify all four accounts after provisioning.

Shared Kubernetes provisioning and runtime API verification remain pending.
