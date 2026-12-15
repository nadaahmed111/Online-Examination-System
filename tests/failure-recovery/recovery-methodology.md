# ExamRush - Failure and Recovery Testing

## 1. Objective

Evaluate service availability and recovery time
after controlled application failures.

## 2. Deployment Models

- Native VM
- Docker Compose
- Kubernetes

## 3. Testing Metrics

- Observed recovery time (seconds)
- Service downtime
- Successful health checks
- Failed health checks
- HTTP status codes
- Response time
- Replica restoration time, where applicable

## 4. Testing Tools

- recovery-monitor.sh
- curl
- systemctl
- Docker Compose
- kubectl

## 5. Recovery Monitoring

The recovery-monitor.sh script periodically sends
HTTP requests to the application endpoint.

The following information is recorded:

- Timestamp
- HTTP status code
- Response time
- Service availability status (UP or DOWN)

HTTP 200 indicates that the monitored endpoint
is available.

Connection failures and unexpected HTTP status
codes are recorded as DOWN.

Results are automatically saved in CSV format
inside the tests/results directory.

## 6. Native VM Recovery Testing

1. Verify that the application is running.
2. Start the recovery monitoring script.
3. Simulate a controlled application process failure.
4. Observe the configured systemd restart policy.
5. Record when the application becomes available.
6. Verify application and database connectivity.
7. Restore the original configuration if necessary.

If automatic restart is not configured, document
manual recovery separately.

## 7. Docker Compose Recovery Testing

1. Verify that the application containers are running.
2. Start the recovery monitoring script.
3. Simulate an application container failure.
4. Observe the configured container restart policy.
5. Record service recovery time.
6. Verify application and database connectivity.
7. Confirm that persistent volumes remain available.

## 8. Kubernetes Recovery Testing

1. Verify that application pods are ready.
2. Start monitoring the application Service.
3. Simulate the failure of one application pod.
4. Observe Kubernetes pod replacement.
5. Record service availability during recovery.
6. Measure the time until replacement pods are ready.
7. Verify application and database connectivity.

With multiple replicas, the application may remain
available while a failed pod is being replaced.

Service recovery time and pod restoration time
must be recorded separately.

## 9. Recovery Time Calculation

Observed Recovery Time =
First Successful Check After Failure
- First Failed Check

The monitoring script sleeps for one second
after each request.

Therefore, the observed recovery time is an
estimate rather than an exact downtime measurement.

If no failed checks are observed, report no
observed service interruption.

## 10. Local Validation Results

Environment: Local Python HTTP Server
Test duration: 20 seconds
Intentional downtime: Approximately 5 seconds

Total health checks: 19
Successful checks: 14
Failed checks: 5

First failed check: 21:56:19.142
First recovered check: 21:56:24.270

Observed recovery time: 5.128 seconds

The monitoring script successfully detected
service failure and recovery.

This was a controlled manual recovery experiment,
not an automatic recovery benchmark.

## 11. Testing Requirements

- Use an authorized testing environment.
- Verify the target before introducing a failure.
- Repeat each recovery test at least three times.
- Record the deployment configuration.
- Record the failure and restart timestamps.
- Keep the database configuration unchanged
  during application recovery tests.
- Verify application functionality after recovery.
- Restore the original deployment configuration.
- Save all results for comparison.

## 12. Expected Outcomes

- Reliable failure detection.
- Successful service restoration.
- Minimal service interruption.
- Identification of recovery limitations.
- Continued availability when redundancy permits.

These are expected outcomes, not measured results.

## 13. Testing Status

The recovery monitoring tool has been successfully
validated using a local Python HTTP server.

Actual ExamRush recovery testing is pending
completion and availability of the Native VM,
Docker Compose and Kubernetes deployments.

Hybrid deployment is excluded from the current
testing phase.
