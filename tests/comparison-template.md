
# ExamRush - Deployment Testing Comparison

## 1. Objective

Compare the performance, scalability, reliability,
data persistence and integration of the three
current ExamRush deployment models.

## 2. Deployment Scope

- Native VM
- Docker Compose
- Kubernetes

Hybrid Deployment is deferred to a later phase.

## 3. Test Environment

| Parameter | Native VM | Docker Compose | Kubernetes |
|---|---|---|---|
| Application version | TBD | TBD | TBD |
| Operating system | TBD | TBD | TBD |
| CPU allocation | TBD | TBD | TBD |
| RAM allocation | TBD | TBD | TBD |
| Database version | TBD | TBD | TBD |
| Student count | TBD | TBD | TBD |
| Exam count | TBD | TBD | TBD |
| Question count | TBD | TBD | TBD |
| Application endpoint | TBD | TBD | TBD |
| Application instances | TBD | TBD | TBD |
| Load generator location | TBD | TBD | TBD |
| Test date | TBD | TBD | TBD |

## 4. Baseline Resource Utilization

| Metric | Native VM | Docker Compose | Kubernetes |
|---|---|---|---|
| Idle CPU usage (%) | TBD | TBD | TBD |
| Idle memory usage (%) | TBD | TBD | TBD |
| Available memory (MiB) | TBD | TBD | TBD |
| Disk utilization (%) | TBD | TBD | TBD |

## 5. Load Testing Results

Requests per run: 1000

Concurrency levels: 1, 10, 50 and 100

Minimum repetitions per scenario: 3

### Concurrency 1

| Metric | Native VM | Docker Compose | Kubernetes |
|---|---|---|---|
| Mean response time (ms) | TBD | TBD | TBD |
| P95 response time (ms) | TBD | TBD | TBD |
| Requests per second | TBD | TBD | TBD |
| Failed requests | TBD | TBD | TBD |
| Non-2xx responses | TBD | TBD | TBD |

### Concurrency 10

| Metric | Native VM | Docker Compose | Kubernetes |
|---|---|---|---|
| Mean response time (ms) | TBD | TBD | TBD |
| P95 response time (ms) | TBD | TBD | TBD |
| Requests per second | TBD | TBD | TBD |
| Failed requests | TBD | TBD | TBD |
| Non-2xx responses | TBD | TBD | TBD |

### Concurrency 50

| Metric | Native VM | Docker Compose | Kubernetes |
|---|---|---|---|
| Mean response time (ms) | TBD | TBD | TBD |
| P95 response time (ms) | TBD | TBD | TBD |
| Requests per second | TBD | TBD | TBD |
| Failed requests | TBD | TBD | TBD |
| Non-2xx responses | TBD | TBD | TBD |

### Concurrency 100

| Metric | Native VM | Docker Compose | Kubernetes |
|---|---|---|---|
| Mean response time (ms) | TBD | TBD | TBD |
| P95 response time (ms) | TBD | TBD | TBD |
| Requests per second | TBD | TBD | TBD |
| Failed requests | TBD | TBD | TBD |
| Non-2xx responses | TBD | TBD | TBD |

## 6. Resource Utilization Under Load

Use equivalent workloads and monitoring windows.

Record the monitoring scope and distinguish host-level
measurements from container or pod measurements.

| Metric | Native VM | Docker Compose | Kubernetes |
|---|---|---|---|
| Monitoring scope | TBD | TBD | TBD |
| Monitoring duration (s) | TBD | TBD | TBD |
| Average CPU usage (%) | TBD | TBD | TBD |
| Peak CPU usage (%) | TBD | TBD | TBD |
| Average memory usage (%) | TBD | TBD | TBD |
| Peak memory usage (%) | TBD | TBD | TBD |
| Average memory usage (MiB) | TBD | TBD | TBD |

## 7. Scalability Testing

### Native VM

| Configuration | Throughput | P95 (ms) | CPU (%) | RAM (%) |
|---|---|---|---|---|
| Baseline resources | TBD | TBD | TBD | TBD |
| Increased CPU | TBD | TBD | TBD | TBD |
| Increased RAM | TBD | TBD | TBD | TBD |

### Docker Compose

| App containers | Throughput | P95 (ms) | CPU (%) | RAM (%) |
|---|---|---|---|---|
| 1 | TBD | TBD | TBD | TBD |
| 2 | TBD | TBD | TBD | TBD |
| 3 | TBD | TBD | TBD | TBD |

### Kubernetes

| App replicas | Throughput | P95 (ms) | CPU (%) | RAM (%) |
|---|---|---|---|---|
| 1 | TBD | TBD | TBD | TBD |
| 2 | TBD | TBD | TBD | TBD |
| 3 | TBD | TBD | TBD | TBD |

Record resource allocations, load balancing configuration
and database configuration for each scaling experiment.

## 8. Failure Recovery Testing

| Metric | Native VM | Docker Compose | Kubernetes |
|---|---|---|---|
| Failure scenario | TBD | TBD | TBD |
| Recovery mechanism | TBD | TBD | TBD |
| Automatic recovery | TBD | TBD | TBD |
| First failed check | TBD | TBD | TBD |
| First recovered check | TBD | TBD | TBD |
| Observed recovery interval (s) | TBD | TBD | TBD |
| Failed availability checks | TBD | TBD | TBD |
| Full service restoration | TBD | TBD | TBD |

Recovery measurements must distinguish manual
restart from automatic recovery.

If no failed checks are observed, record
"No observed interruption" rather than assuming
that the recovery time was exactly zero.

## 9. Data Persistence Testing

| Verification | Native VM | Docker Compose | Kubernetes |
|---|---|---|---|
| Submission exists before restart | TBD | TBD | TBD |
| Submission exists after restart | TBD | TBD | TBD |
| Student identity preserved | TBD | TBD | TBD |
| Exam identity preserved | TBD | TBD | TBD |
| Attempt status preserved | TBD | TBD | TBD |
| Score preserved | TBD | TBD | TBD |
| Answers preserved | TBD | TBD | TBD |
| Submission timestamp preserved | TBD | TBD | TBD |
| Application restart test | TBD | TBD | TBD |
| Database restart test | TBD | TBD | TBD |
| Final persistence result | TBD | TBD | TBD |

## 10. Integration Testing

| Test Case | Native VM | Docker Compose | Kubernetes |
|---|---|---|---|
| Application connectivity | TBD | TBD | TBD |
| Database connectivity | TBD | TBD | TBD |
| Expected database counts | TBD | TBD | TBD |
| CSRF token retrieval | TBD | TBD | TBD |
| Student authentication | TBD | TBD | TBD |
| Instructor authentication | TBD | TBD | TBD |
| Role authorization | TBD | TBD | TBD |
| Published exam retrieval | TBD | TBD | TBD |
| Exam attempt creation | TBD | TBD | TBD |
| Exam attempt resume | TBD | TBD | TBD |
| Question retrieval | TBD | TBD | TBD |
| Exam submission | TBD | TBD | TBD |
| Score verification | TBD | TBD | TBD |
| Exam history retrieval | TBD | TBD | TBD |
| Database consistency | TBD | TBD | TBD |
| Logout verification | TBD | TBD | TBD |
| Final integration result | TBD | TBD | TBD |

## 11. Individual Test Run Record

Complete one record for every test repetition.

| Field | Value |
|---|---|
| Test ID | TBD |
| Deployment | TBD |
| Application version | TBD |
| Test scenario | TBD |
| Repetition number | TBD |
| Concurrency | TBD |
| Start time | TBD |
| End time | TBD |
| Mean response time | TBD |
| P95 response time | TBD |
| Throughput | TBD |
| Failed requests | TBD |
| Non-2xx responses | TBD |
| CPU usage | TBD |
| Memory usage | TBD |
| Evidence file | TBD |
| Test result | TBD |
| Observations | TBD |

Retain individual run results before calculating
summary statistics.

## 12. Result Classification

- PASS: The defined test requirements were satisfied.
- FAIL: One or more test requirements were not satisfied.
- BLOCKED: Testing could not proceed due to a dependency.
- TBD: The result has not yet been recorded.
- N/A: The metric is not applicable to the scenario.

## 13. Final Deployment Comparison

| Evaluation Area | Native VM | Docker Compose | Kubernetes |
|---|---|---|---|
| Response time | TBD | TBD | TBD |
| Throughput | TBD | TBD | TBD |
| Resource efficiency | TBD | TBD | TBD |
| Scalability | TBD | TBD | TBD |
| Failure recovery | TBD | TBD | TBD |
| Data persistence | TBD | TBD | TBD |
| Integration reliability | TBD | TBD | TBD |

## 14. Findings and Recommendations

### Performance Findings

Pending actual deployment measurements.

### Scalability Findings

Pending actual scaling experiments.

### Reliability Findings

Pending authorized failure and recovery tests.

### Data Persistence Findings

Pending database persistence verification.

### Integration Findings

Pending full application workflow testing.

### Final Recommendation

No deployment recommendation can be established
until comparable experimental results are available.

## 15. Limitations and Test Status

Actual deployment evaluation is pending.

Local practice and mock validation results must
not be substituted for actual deployment measurements.

All conclusions must be supported by recorded
experimental evidence.

Hybrid Deployment remains outside the current
evaluation scope.
