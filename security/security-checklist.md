# ExamRush Security Checklist

Use this as a review checklist with Haneen (application/backend), Nada (Kubernetes application deployment), Omar (VM/Docker) and Toumas (hybrid database networking). Mark an item complete only after recording evidence; `N/A` requires a reason.

## Application and authentication — coordinate with Haneen

- [ ] Passwords use a modern salted password-hashing algorithm; no plaintext or reversible storage.
- [ ] Authentication errors do not disclose whether an account exists; login and recovery attempts are rate-limited.
- [ ] Session identifiers rotate after login and role changes; logout invalidates the session.
- [ ] Session cookies use `Secure`, `HttpOnly` and an appropriate `SameSite` policy over HTTPS; session expiry is enforced.
- [ ] Every protected route checks authentication and role server-side; access defaults to deny.
- [ ] Instructor exam operations verify ownership on every read, update, publish and delete.
- [ ] Student grade and submission queries are scoped to the authenticated student or an authorized instructor.
- [ ] SQL statements use parameterized queries; user input is validated on the server for type, range, length and allowed values.
- [ ] Rendered user-controlled content is contextually escaped; state-changing requests have CSRF protection.
- [ ] Responses and logs avoid stack traces, SQL details, passwords, session tokens and unnecessary student data.

## Examination integrity — coordinate with Haneen

- [ ] Draft, unpublished, closed and not-yet-open exams are inaccessible to unauthorized users.
- [ ] Answer keys and grading fields never appear in student payloads before authorized release.
- [ ] Exam timing and deadline decisions are made server-side using trusted time.
- [ ] Submission ownership, exam eligibility and attempt policy are checked server-side.
- [ ] Duplicate submissions are rejected or handled idempotently according to the approved attempt policy.
- [ ] Student roles cannot set or update scores; grade changes require authorization and are auditable.
- [ ] Audit events capture actor, target, action, timestamp and outcome for publishing, grading and privileged access.

## Kubernetes and database — coordinate with Nada

- [x] PostgreSQL on the VM uses a StatefulSet, an internal ClusterIP Service, and a bound 5 GiB PersistentVolumeClaim.
- [ ] PVC capacity, storage class, access mode and reclaim/backup expectations are documented.
- [ ] Database name/user are non-secret ConfigMap settings; the password is a Secret and no real credential is committed.
- [ ] Secret read access is limited through RBAC; encryption at rest is enabled where the cluster supports it.
- [x] Fresh database initialization creates the shared schema with no synthetic rows. The fixture is opt-in, and a restarted test database kept its data.
- [ ] Readiness, liveness and startup probes are configured and their behavior is observed in the target cluster.
- [x] NetworkPolicy enforcement verified on the VM for PostgreSQL TCP 5432. The app test Pod connected, and test Pods with an unrelated label or namespace timed out.
- [ ] Database egress and app egress are restricted to documented dependencies; DNS/monitoring/backup exceptions are explicit.
- [ ] Pods run non-root, drop Linux capabilities, disable privilege escalation, avoid unnecessary service-account tokens and set resource limits.
- [ ] Image tags/digests are reviewed and images/dependencies are scanned before release.
- [ ] Database backups are stored separately from the PVC and a restore is tested before production use.

## VM, Docker and hybrid deployment — coordinate with Omar and Toumas

- [ ] Host firewall exposes only required application/administration ports; PostgreSQL is not open to untrusted networks.
- [ ] Docker containers use least privilege, resource limits, restart/health behavior and a non-root user where supported.
- [ ] Docker daemon and host administration access are restricted; no privileged container is used without a documented reason.
- [ ] Hybrid database traffic uses an encrypted channel, explicit source/destination allowlists and a least-privilege database account.
- [ ] Real credentials and private keys are absent from Git, container layers, screenshots, logs and shell history.
- [ ] Security updates and image/dependency scan findings have an owner and remediation deadline.

## Security verification — after the integrated app is available

- [ ] Test unauthenticated and wrong-role access to instructor routes.
- [ ] Test cross-student grade and submission access with two synthetic accounts.
- [ ] Test access to unpublished, closed and not-yet-open examinations.
- [ ] Test that answer keys are absent from student-visible responses before release.
- [ ] Test SQL injection, XSS, CSRF and server-side input-validation cases in an authorized environment.
- [ ] Test login throttling and session cookie/rotation/logout behavior.
- [ ] Test duplicate submissions, concurrent submissions and unauthorized grade updates.
- [x] Scan prototype dependencies, the prototype app image, and the VM PostgreSQL image. The report records findings and a pip upgrade retest.
- [ ] Rebuild and rescan the release images, and track the remaining image findings before deployment.
- [ ] Test database connectivity from the app and failure of connectivity from an unauthorized Pod.
- [x] Verified Pod recreation and a separate PostgreSQL backup restore on the Ubuntu VM. Scheduled backups and retention still need agreement before production.

## Evidence record

| Date | Environment/commit | Check | Result | Evidence or issue | Owner |
|---|---|---|---|---|---|
| 2026-12-09 | Ubuntu Minikube | Runtime privilege check | Passed | The app role can read prototype counts. It cannot read the answer key, insert students, or create objects in the public schema. | Moaz |
| 2026-12-09 | Ubuntu VM prototype images | Image and dependency audit | Findings recorded | See [the security report](security-report.md) for severities, remediation, and the isolated pip retest. | Moaz |
| Pending | Integrated app | App security and examination workflows | Open | Authentication exists in the backend branch. The shared Kubernetes app and examination write paths are pending. | Moaz / Haneen |
