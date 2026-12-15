
# ExamRush - Testing and Evaluation

## 1. Overview

This directory contains testing tools and methodologies
for evaluating the ExamRush deployment models.

The testing framework focuses on:

- Response time
- Throughput
- CPU utilization
- Memory utilization
- Scalability
- Failure recovery
- Data persistence
- Integration testing

## 2. Deployment Models

The current testing scope includes:

1. Native VM Deployment
2. Docker Compose Deployment
3. Kubernetes Deployment

Hybrid Deployment is excluded from the current testing
phase and will be evaluated separately in a later stage.

## 3. Testing Directory Structure

```text
tests/
├── README.md
├── performance/
│   ├── baseline.sh
│   ├── load-test.sh
│   ├── resource-monitor.sh
│   └── scalability.md
├── failure-recovery/
│   ├── recovery-monitor.sh
│   └── recovery-methodology.md
├── persistence/
│   ├── persistence-check.sql
│   └── persistence-methodology.md
├── integration/
│   ├── integration-test.py
│   └── integration-methodology.md
└── results/
```

## 4. Required Tools

- Bash
- Python 3
- curl
- Apache Benchmark (ab)
- sysstat (mpstat and sar)
- PostgreSQL Client (psql)

Install the required tools on Ubuntu:

```bash
sudo apt update
sudo apt install -y curl apache2-utils sysstat python3 postgresql-client
```

Docker Compose and kubectl are required only where
the corresponding deployment is being managed.

## 5. Baseline Testing

Collect system information before applying workload:

```bash
./tests/performance/baseline.sh
```

The baseline includes:

- Operating system information
- CPU count
- Memory information
- Disk utilization
- CPU utilization
- System resource statistics

## 6. Load Testing

Usage:

```bash
./tests/performance/load-test.sh URL DEPLOYMENT_NAME
```

The script executes 1000 HTTP requests at each
of the following concurrency levels:

- 1
- 10
- 50
- 100

Collected metrics include:

- Requests per second
- Response time
- Response time percentiles
- Completed requests
- Failed requests

Non-2xx responses must also be reviewed.

The target endpoint should return a stable response
during Apache Benchmark testing.

## 7. Resource Monitoring

Usage:

```bash
./tests/performance/resource-monitor.sh DEPLOYMENT_NAME DURATION
```

The script collects CPU and memory statistics
at approximately one-second intervals.

Monitoring should begin before the workload starts
and continue until after the workload finishes.

Host-level measurements include other processes
running on the monitored machine.

## 8. Scalability Testing

Scalability testing evaluates system behavior
under increasing workload and resource capacity.

The detailed methodology is available in:

[Scalability Methodology](performance/scalability.md)

## 9. Failure Recovery Testing

Usage:

```bash
./tests/failure-recovery/recovery-monitor.sh URL DEPLOYMENT_NAME DURATION
```

The script periodically checks application availability
and records:

- Timestamp
- HTTP status code
- Response time
- Availability status

Recovery time is estimated from the first failed
check to the first successful check after failure.

Failure scenarios must be performed only in
authorized testing environments.

See:

[Recovery Methodology](failure-recovery/recovery-methodology.md)

## 10. Data Persistence Testing

Data persistence testing verifies that committed
exam submissions and associated answers remain
unchanged after deployment restarts.

The read-only verification query is available in:

[persistence-check.sql](persistence/persistence-check.sql)

Using approved PostgreSQL connection settings,
run the query before the restart:

```bash
psql -X -q --csv -v ON_ERROR_STOP=1 \
  -v submission_id=123 \
  -f tests/persistence/persistence-check.sql > before.csv
```

Repeat after the restart:

```bash
psql -X -q --csv -v ON_ERROR_STOP=1 \
  -v submission_id=123 \
  -f tests/persistence/persistence-check.sql > after.csv
```

Replace 123 with the actual dedicated test submission ID.

Verify that both outputs contain the expected submission
and complete answer records before comparing them:

```bash
diff -u before.csv after.csv
```

Identical empty outputs do not constitute a successful
persistence test.

Do not store database credentials in the repository.

See:

[Persistence Methodology](persistence/persistence-methodology.md)

## 11. Integration Testing

Usage:

```bash
./tests/integration/integration-test.py URL DEPLOYMENT_NAME \
  --students 1000 --exams 5 --questions 50
```

The expected database counts must be independently
verified and adjusted for each test environment.

The script checks:

- HTTP connectivity
- Application identity
- Application status
- Reported database connectivity
- Expected student count
- Expected exam count
- Expected question count

Exit codes:

- 0: Connectivity checks passed
- 1: Connectivity checks failed

Full integration testing also includes authentication,
exam attempts, question retrieval, exam submission,
results verification and database consistency.

These additional workflow checks are documented
but are not automated by the connectivity script.

See:

[Integration Methodology](integration/integration-methodology.md)

## 12. Fair Testing Conditions

For meaningful deployment comparisons:

- Use the same application version.
- Use equivalent database datasets.
- Use the same endpoint and workload.
- Record hardware and resource allocations.
- Use equivalent network conditions.
- Perform a warm-up before measurement.
- Repeat each scenario at least three times.
- Record average and peak resource utilization.
- Record errors and unsuccessful requests.
- Restore the original configuration after testing.

Where possible, generate workload from a separate
machine to avoid affecting server resource measurements.

## 13. Local Tool Validation

The testing tools were validated using temporary
local Python HTTP servers.

The integration connectivity script was tested
against four scenarios:

| Scenario | Expected | Observed | Validation |
|---|---|---|---|
| Correct JSON | PASS | PASS | PASS |
| Incorrect student count | FAIL | FAIL | PASS |
| Invalid JSON | FAIL | FAIL | PASS |
| Server unavailable | FAIL | FAIL | PASS |

These tests validate the behavior of the testing tools.

They do not represent actual ExamRush deployment
performance or end-to-end integration results.

## 14. Results Collection

Generated performance, resource monitoring and recovery
results are stored in:

```text
tests/results/
```

Raw local results should not be committed automatically.

Reviewed results should be recorded in the deployment
comparison report.

## 15. Current Testing Status

- Baseline collection: locally validated
- Load testing: locally validated
- Resource monitoring: locally validated
- Recovery monitoring: locally validated
- Scalability methodology: prepared
- Persistence methodology: prepared
- Persistence SQL execution: pending
- Connectivity integration script: mock validated
- Full application workflow testing: pending
- Native VM evaluation: pending
- Docker Compose evaluation: pending
- Kubernetes evaluation: pending
- Hybrid evaluation: deferred

Actual deployment evaluation requires working deployment
endpoints, approved test accounts and equivalent datasets.
