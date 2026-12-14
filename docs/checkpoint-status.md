# ExamRush Checkpoint Status

- **Role:** Kubernetes Infrastructure and Cybersecurity Engineer
- **Infrastructure branch:** `feature/k8s-infra`
- **Status date:** 2026-12-09

This document tracks work against the assignment provided for ExamRush. It distinguishes work implemented and verified in the current prototype from work that depends on team coordination, the integrated website, or GitHub access.

## Completed

### Kubernetes database infrastructure

- Prepared a Minikube cluster on the Ubuntu VM and deployed the PostgreSQL 18 database in the `examrush` namespace.
- Added a PostgreSQL StatefulSet, internal ClusterIP Service, 5 GiB PersistentVolumeClaim, ConfigMaps, and a Secret example file.
- Kept real database credentials in a Kubernetes Secret; the real values are not stored in the repository.
- Added database initialization SQL, including a non-superuser application account with read-only access to the prototype's students, exams, and questions tables.
- Configured readiness and liveness probes, resource requests and limits, and container security settings.
- Rendered the Kustomize configuration and applied it to the VM cluster.
- Verified the database Pod is Ready, the PVC is Bound, and the application account can connect through the internal Service and read the synthetic dataset (1,000 students, 5 exams, 50 questions).
- Recreated the database Pod and verified the data remained available on the persistent volume.
- Verified on the VM that the database NetworkPolicy allows the app-labeled Pod in `examrush`, blocks clients without the correct label or namespace, and restricts outbound traffic while allowing CoreDNS.
- Verified backup and restore before applying Haneen’s migrations to the VM database. The same PVC retained the original 1,000 students, 5 exams, and 50 questions.
- Documented setup and operating steps in `k8s/README.md`.

### Security design and documentation

- Created `security/threat-model.md` to identify key assets, threats, and mitigations.
- Created `security/security-checklist.md` with application, examination integrity, infrastructure, and operational requirements.
- Added a security testing plan under `security/security-tests/README.md`.
- Created `security/security-report.md` to record the current prototype's security status and follow-up work.
- Audited the built prototype app and VM PostgreSQL images, plus the installed Python packages. The security report records the findings and a successful disposable pip upgrade retest.
- Updated `.gitignore` to exclude real Kubernetes Secret manifest files.

## Remaining

### Git and team coordination

- Confirm Kubernetes naming, labels, DB connection settings, and integration expectations with Nada.
- Review the [security checklist](../security/security-checklist.md) with Haneen as the application features become available.
- Coordinate VM firewall, Docker, database account, and credential-management review with Omar.
- Coordinate hybrid database access and secure communications with Toumas.

### Kubernetes and infrastructure security

- Repeat the NetworkPolicy checks if the deployment moves to a different cluster or network plugin.
- Agree and verify the final app-to-database labels and connection settings when the application Deployment is available.
- Define and verify the required firewall rules, restricted ports, HTTPS/TLS, and hybrid database access for the final deployment.
- Agree on scheduled backup storage, retention, and ownership.
- Rebuild and scan the release images to address prototype scan findings. Retest the release build before deployment.

### Application security and examination integrity

The current prototype does not contain the integrated website and backend needed to verify these controls. They remain requirements for implementation and review with the application owner:

- Password hashing, secure sessions, role-based access control, login rate limiting, input validation, CSRF and XSS protections, SQL injection prevention, and safe error handling.
- Instructor exam ownership checks, student grade privacy, and protection against unauthorized grade changes.
- Access restrictions for unpublished or closed exams, protection of answer keys, server-side exam timing, and duplicate submission prevention.
- Audit logging for important exam and account actions.
- Authorized application security tests, including access-control tests, injection tests, session tests, and web vulnerability scanning, after the integrated site is ready.

## Current limitations

- This checkpoint deploys the database only; application Deployment, Service, and scaling are outside this database workstream and are owned by the application/Kubernetes team.
- Full application security testing waits for deployment of the integrated app.
- The database infrastructure and database integration are merged in [PR #8](https://github.com/nadaahmed111/ExamRush/pull/8) and [PR #11](https://github.com/nadaahmed111/ExamRush/pull/11). The permissions proven on the VM are in [PR #13](https://github.com/nadaahmed111/ExamRush/pull/13).
