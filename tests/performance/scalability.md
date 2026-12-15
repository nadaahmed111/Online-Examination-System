# ExamRush - Scalability Testing

## 1. Objective

Evaluate the ability of ExamRush to handle increasing
workloads and additional computing resources.

## 2. Deployment Models

- Native VM
- Docker Compose
- Kubernetes

## 3. Testing Metrics

- Average response time (ms)
- P95 response time (ms)
- Throughput (requests/second)
- Failed requests
- HTTP error responses
- Average and peak CPU usage (%)
- Average and peak memory usage (%)

## 4. Workload Configuration

- Requests per test: 1000
- Concurrency levels: 1, 10, 50, 100
- Repeat each test at least three times.
- Use the same application version and dataset.
- Use the same endpoint and workload.
- Record allocated CPU and memory resources.
- Allow the system to stabilize between tests.

## 5. Native VM Scaling

Test the application with its initial resource allocation.

Evaluate vertical scaling by increasing CPU and RAM
when sufficient host resources are available.

Application worker scaling may also be evaluated
as a separate experiment.

Repeat the same workload and compare the results.

## 6. Docker Compose Scaling

Evaluate horizontal scaling using:

- 1 application container
- 2 application containers
- 3 application containers

Use a shared database and a suitable load balancer.

Verify that requests reach the application replicas.

Repeat the same workload for each configuration.

## 7. Kubernetes Scaling

Evaluate horizontal scaling using:

- 1 application pod
- 2 application pods
- 3 application pods

Wait until all requested replicas are ready.

Send requests through the Kubernetes Service.

Keep the database configuration unchanged.

Repeat the same workload for each replica count.

## 8. Testing Procedure

1. Verify application and database connectivity.
2. Record the deployment configuration.
3. Collect the system baseline.
4. Run a warm-up test.
5. Start CPU and memory monitoring.
6. Execute the load test.
7. Save all monitoring and benchmark results.
8. Change the scaling configuration.
9. Repeat the same testing procedure.
10. Compare the collected results.
11. Restore the original configuration.

## 9. Available Testing Tools

- baseline.sh
- load-test.sh
- resource-monitor.sh
- ApacheBench
- curl
- mpstat
- sar

Docker and Kubernetes monitoring tools will be
used when the deployment environments are available.

## 10. Expected Outcomes

- Higher throughput when additional resources help.
- Stable or reduced response times.
- Acceptable resource utilization.
- Low request failure rates.
- Identification of application and database bottlenecks.

These are expected outcomes, not measured results.

## 11. Testing Status

The testing tools have been validated using a local
Python HTTP server.

Actual ExamRush scalability testing is pending
completion and availability of the deployment models.

Hybrid deployment is excluded from the current
testing phase.
