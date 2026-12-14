# ExamRush Authorized Security Test Plan

Run these checks only against the team's own development or staging environment, using synthetic accounts and records. Do not test public or third-party systems. Record the commit, environment, tool/version, date, finding severity, remediation and retest result in `../security-report.md`.

## Application tests (wait for integrated backend)

- Attempt instructor routes while unauthenticated and as a student; expect denial without sensitive data.
- Create two synthetic students and verify neither can retrieve the other's grades, answers or submissions by changing a URL or request identifier.
- Verify an instructor cannot read, change, publish or delete another instructor's exam.
- Verify drafts and exams outside their permitted time window cannot be fetched or started by students.
- Inspect student-facing responses to confirm correct answers and internal grading data are absent before release.
- Submit the same exam twice and concurrently; verify the documented attempt policy is enforced consistently.
- Submit a grade change as a student; verify it is rejected and a privileged grade change produces an audit event.
- Review query parameterization, output escaping, and CSRF defenses. Exercise existing regression tests when those controls are implemented.
- Check login rate limits, session rotation, logout invalidation, cookie flags and generic error handling.

## Infrastructure tests (after cluster deployment)

- Confirm the PostgreSQL Service is `ClusterIP` and is not exposed through a NodePort, LoadBalancer or host port.
- Verify the approved app Pod can connect on TCP 5432 and an unrelated Pod cannot; confirm the selected CNI enforces NetworkPolicy.
- Confirm PostgreSQL runs non-root with dropped capabilities, no service-account token, read-only root filesystem and bounded resources.
- Recreate the PostgreSQL Pod without deleting its PVC; verify the schema and synthetic row counts persist.
- Test a separate backup restore into a clean development volume before claiming recoverability.
- Scan the built image and application dependencies with the approved Trivy/dependency tool versions; review and record each finding.

## Ubuntu VM terminal demo

On the VM, from a checkout of this branch, run `bash security/kubernetes-demo.sh`. It expects the existing Minikube profile named `minikube` and the PostgreSQL deployment in `examrush`. It shows the StatefulSet, Pod, internal Service, PVC, and NetworkPolicy, then queries table counts and privileges as the app login without displaying credentials. The query uses loopback inside the database Pod. The report records the separate tests through the Service and the NetworkPolicy checks from temporary client Pods.
