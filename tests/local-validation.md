
# ExamRush - Local Testing Tool Validation

## 1. Validation Overview

Date: December 15, 2026

Environment: Local Ubuntu Virtual Machine

Hostname: toumas-examrush

Branch: feature/performance-testing

Purpose: Validate the testing tools before applying
them to the actual ExamRush deployment models.

Temporary Python HTTP servers were used for
performance, recovery and connectivity validation.

These results are not actual ExamRush deployment
benchmark results.

## 2. System Baseline

| Metric | Observed Value |
|---|---|
| CPU allocation | 2 vCPUs |
| Total memory | 3.3 GiB |
| Used memory | 1.4 GiB |
| Available memory | 1.9 GiB |
| Disk utilization | 54% |
| Average idle CPU | 98.47% |
| Average non-idle CPU | 1.53% |

Validation status: PASS

The baseline script successfully collected
system and resource information.

## 3. Load Testing Validation

Target: Local static Python HTTP server

Requests per scenario: 1000

| Concurrency | Completed | Failed | Requests/sec | P95 (ms) |
|---|---:|---:|---:|---:|
| 1 | 1000 | 0 | 1499.16 | 1 |
| 10 | 1000 | 0 | 1571.07 | 6 |
| 50 | 1000 | 0 | 1419.57 | 7 |
| 100 | 1000 | 0 | 1638.57 | 9 |

Total completed requests: 4000

Total failed requests: 0

Validation status: PASS

The initial practice run used a changing directory
listing, which caused response-length mismatches.

The target was replaced with a fixed static response,
and the corrected test completed successfully.

The concurrency-1 result included a benchmark
reliability warning and should be interpreted cautiously.

## 4. Resource Monitoring Validation

Monitoring duration: 40 seconds

Workload duration: approximately 30 seconds

Concurrency: 10

| Metric | Observed Value |
|---|---|
| Completed requests | 54557 |
| Failed requests | 0 |
| Throughput | 1818.50 requests/sec |
| Mean measured response time | 5 ms |
| P95 response time | 6 ms |
| P99 response time | 8 ms |
| Maximum response time | 2035 ms |
| Average CPU utilization | 42.74% |
| Peak CPU utilization | 70.15% |
| Average memory utilization | 33.66% |
| Peak memory utilization | 34.97% |

Validation status: PASS

CPU and memory averages cover the complete
40-second monitoring window.

The workload generator and temporary HTTP server
were running on the same virtual machine.

Therefore, resource measurements include both
the workload generator and the server, as well
as other host processes.

## 5. Failure Recovery Validation

A temporary HTTP server was manually stopped
and restarted while availability monitoring
was running.

| Metric | Observed Value |
|---|---|
| Total availability checks | 19 |
| Successful checks | 14 |
| Failed checks | 5 |
| First failed check | 21:56:19.142 |
| First recovered check | 21:56:24.270 |
| Observed recovery interval | 5.128 seconds |
| Recovery method | Manual restart |

Validation status: PASS

The monitoring script successfully detected
the interruption and subsequent recovery.

The observed recovery interval is approximate
because availability is checked periodically.

This experiment validates recovery monitoring,
not automatic deployment recovery.

## 6. Integration Connectivity Validation

The integration script was tested against
a temporary server returning mock JSON data.

| Scenario | Expected | Observed | Validation |
|---|---|---|---|
| Correct JSON response | PASS | PASS | PASS |
| Incorrect student count | FAIL | FAIL | PASS |
| Invalid JSON response | FAIL | FAIL | PASS |
| Server unavailable | FAIL | FAIL | PASS |

Additional checks:

- Python syntax validation: PASS
- Positive regression test: PASS
- Negative regression test: PASS
- Expected versus actual error reporting: PASS
- Failure exit code validation: PASS

All four mock scenarios behaved as expected.

The mock server was stopped after validation.

These checks do not establish actual database
connectivity or full application integration.

## 7. Data Persistence Preparation

The persistence methodology and read-only
SQL verification query have been prepared.

Execution against an actual dedicated exam
submission is pending.

Validation status: PENDING

## 8. Scalability Preparation

The scalability methodology has been prepared
for Native VM, Docker Compose and Kubernetes.

Actual scaling experiments have not yet
been performed.

Validation status: PENDING

## 9. Limitations

- Temporary HTTP servers were used.
- Actual ExamRush deployments were not benchmarked.
- The load generator shared the monitored host.
- Local measurements are not deployment comparisons.
- Automatic recovery was not evaluated.
- Database persistence has not yet been verified.
- Full authentication and exam workflow testing is pending.
- Local validation scenarios were not repeated three times.

## 10. Final Validation Summary

| Testing Component | Status |
|---|---|
| Baseline collection | Locally validated |
| Load testing | Locally validated |
| Resource monitoring | Locally validated |
| Recovery monitoring | Locally validated |
| Connectivity integration script | Mock validated |
| Scalability methodology | Prepared |
| Persistence methodology | Prepared |
| Full integration methodology | Prepared |
| Native VM evaluation | Pending |
| Docker Compose evaluation | Pending |
| Kubernetes evaluation | Pending |
| Hybrid evaluation | Deferred |

The testing framework is prepared for integration
with the actual deployment environments.

Final evaluation requires working deployment
endpoints, equivalent datasets, dedicated test
accounts and authorized failure scenarios.
