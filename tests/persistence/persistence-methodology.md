# ExamRush - Data Persistence Testing

## 1. Objective

Verify that application data remains available
and unchanged after service restarts and
controlled component failures.

## 2. Deployment Models

- Native VM
- Docker Compose
- Kubernetes

## 3. Database Tables

The current database schema contains:

- students
- instructors
- exams
- questions
- exam_attempts
- submissions
- answers

## 4. Persistence Mechanisms

### Native VM

PostgreSQL stores data in its persistent
data directory on the VM disk.

### Docker Compose

PostgreSQL should use a persistent Docker
volume to retain data after container
restarts and recreation.

### Kubernetes

PostgreSQL should use a Persistent Volume
and Persistent Volume Claim to retain data
after database pod replacement.

## 5. Test Data

Use dedicated synthetic test data in an
authorized testing environment.

The test should include:

- Student ID
- Exam ID
- Attempt ID
- Submission ID
- Exam score
- Total questions
- Selected answers
- Submission timestamp

Test data must be committed to the database
before restarting any component.

## 6. General Testing Procedure

1. Verify application and database connectivity.
2. Create a dedicated test exam submission.
3. Verify that the submission was saved.
4. Record the test record identifiers.
5. Export the selected database records.
6. Restart the selected component.
7. Wait until the service becomes available.
8. Retrieve the same database records.
9. Compare the before and after results.
10. Record PASS or FAIL.
11. Restore the original configuration.
12. Remove only the dedicated test data.

## 7. Native VM Persistence Testing

1. Verify the PostgreSQL data directory.
2. Record the test submission and answers.
3. Restart the application service.
4. Verify that the test data remains unchanged.
5. Restart PostgreSQL as a separate test.
6. Verify the same test data again.
7. Record and compare the results.

## 8. Docker Compose Persistence Testing

1. Verify the database volume configuration.
2. Record the test submission and answers.
3. Restart the application container.
4. Verify the stored test data.
5. Restart the database container separately.
6. Verify the stored test data again.
7. Recreate the database container while
   preserving its persistent volume.
8. Verify the same test records.
9. Record and compare the results.

Do not delete the persistent database volume
during this test.

## 9. Kubernetes Persistence Testing

1. Verify the database PVC is bound.
2. Record the test submission and answers.
3. Replace an application pod.
4. Verify that the test data remains unchanged.
5. Replace the database pod separately.
6. Wait until the database becomes ready.
7. Verify that the persistent storage is mounted.
8. Retrieve and compare the same test records.
9. Record the results.

Do not delete the Persistent Volume Claim
or Persistent Volume during this test.

## 10. Validation Criteria

PASS:

- All selected test records remain available.
- Record identifiers remain unchanged.
- Exam scores remain unchanged.
- Selected answers remain unchanged.
- Submission timestamps remain unchanged.
- Application functionality is restored.

FAIL:

- Expected records are missing.
- Stored values have changed unexpectedly.
- Database integrity is compromised.
- Application functionality is not restored.

If the environment is unavailable or the test
cannot be completed, record BLOCKED.

## 11. Testing Tools

- PostgreSQL client (psql)
- SQL SELECT queries
- diff
- curl
- systemctl
- Docker Compose
- kubectl

## 12. Testing Requirements

- Use an authorized testing environment.
- Use synthetic test data only.
- Record the application and database versions.
- Verify persistent storage configuration.
- Test one failure scenario at a time.
- Repeat each scenario at least three times.
- Do not expose database credentials.
- Do not modify unrelated records.
- Do not delete persistent storage.
- Save before and after validation results.

## 13. Expected Outcomes

- No loss of committed test data.
- Consistent examination records.
- Successful retrieval after service recovery.
- Correct persistent storage configuration.

These are expected outcomes, not measured results.

## 14. Testing Status

The persistence testing methodology has been
prepared based on the current database schema.

Actual persistence testing is pending
completion and availability of the Native VM,
Docker Compose and Kubernetes deployments.

Application routes and database permissions
must be verified before executing the tests.

Hybrid deployment is excluded from the current
testing phase.
