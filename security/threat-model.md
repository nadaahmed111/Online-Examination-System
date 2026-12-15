# ExamRush Initial Threat Model

- **Status:** Infrastructure and prototype assessment updated 2026-12-09
- **Scope:** Flask/Gunicorn application, PostgreSQL 18, Docker/Kubernetes deployments, CI and operator workflows
- **Data:** Synthetic seed data today; student records, exam content, answer keys, submissions, grades and credentials in the target system
- **Owners:** Moaz (infrastructure/security), Haneen (backend controls), Nada (Kubernetes application deployment)

## System and trust boundaries

```text
Students / Instructors
        |
        | HTTPS; identity and role checks required
        v
Ingress / reverse proxy (planned)
        |
        v
Flask + Gunicorn application Pods
        |  examrush namespace; DB credential from Secret
        |  TCP 5432 only
        v
PostgreSQL StatefulSet ---- PersistentVolumeClaim
        |                         |
        +---- backup/restore verified on the VM

Operators / CI ---- GitHub source, manifests, image registry, cluster API
```

The database must remain a ClusterIP service with no public or NodePort exposure. Kubernetes NetworkPolicy enforcement depends on a CNI that implements NetworkPolicy; verify the selected Minikube networking setup before relying on the rules.

On the VM, NetworkPolicy and database recovery were verified. The runtime login can run prototype counts and the queries required by Haneen’s authentication and results routes. It has no table writes and cannot read question answer keys. The integrated Kubernetes app will also need a shared session Secret and HTTPS in its target environment. The future write routes require a separate review of object privileges and application ownership checks.

## Assets and security goals

| Asset | Security goal |
|---|---|
| Student identities and grade records | Confidentiality, integrity, access limited to the student and authorized instructors |
| Exam questions, correct answers and unpublished exams | Confidentiality before release; integrity of content and publication state |
| Submissions and calculated scores | Integrity, uniqueness, correct ownership and durable records |
| Account passwords, session tokens and database credentials | Confidentiality, strong verification, rotation and least privilege |
| PostgreSQL data volume and backups | Availability, integrity, access control and tested recovery |
| GitHub repository, CI credentials and cluster credentials | Source integrity, least privilege, secret protection and traceability |
| Audit events | Integrity, useful attribution and retention for security-sensitive actions |

## Threats and initial risk ranking

| Threat (STRIDE) | Example impact | Initial risk | Required mitigation / evidence |
|---|---|---:|---|
| Student accesses another student's grade (EoP/I) | Privacy breach and grade tampering | High | Enforce ownership checks on every server-side query and mutation; negative authorization tests |
| Instructor edits another instructor's exam (EoP/T) | Exam compromise or unauthorized grading | High | Verify instructor ownership for every exam operation; audit privileged changes |
| Correct answers exposed before or during an exam (I/Information disclosure) | Exam integrity failure | High | Keep answer keys server-side; return only safe question fields; validate release window and role |
| SQL injection through request data (T/Information disclosure) | Record disclosure, mutation or deletion | High | Parameterized queries, server-side validation, least-privilege DB account; security review and authorized tests |
| Stolen/weak credentials or session fixation (S/EoP) | Account takeover | High | Approved password hashing, secure cookie flags, session rotation/expiry, rate limits and MFA decision |
| CSRF or XSS against authenticated users (T/EoP) | Unauthorized actions or session abuse | High | Contextual output escaping, CSRF tokens, content security policy, safe browser tests |
| Guessing or replaying exam/submission requests (EoP/T) | Unauthorized exam access or duplicate grading | High | Server-side exam window checks, unique submission constraint/idempotency, authorization and audit logs |
| Database service exposed outside the cluster (Information disclosure/T) | Unauthorized DB access | High | ClusterIP only, NetworkPolicy, firewall controls; verify no external listener/service |
| Secret committed, copied into logs or exposed in process metadata (Information disclosure) | Database compromise | High | Keep real Secret material out of Git, use external secret store where available, restrict RBAC and rotate leaked values |
| Pod/container compromise or excessive privilege (EoP/T) | Cluster or data compromise | Medium-High | Non-root, drop capabilities, read-only root FS, resource limits, patched/pinned images and image scanning |
| PVC loss, corruption or accidental deletion (DoS/T) | Exam and grade loss | High | Persistent storage, backups, restore runbook, access controls, recovery test and monitored capacity |
| Malicious dependency, image or source change (T) | Backdoor or data exfiltration | Medium-High | Review changes, dependency/image scanning, trusted registry provenance and branch protection |
| Insufficient audit coverage (Repudiation) | Cannot investigate grade/exam changes | Medium | Record actor, target, action, timestamp and outcome; protect logs from application users |
| Denial of service / login or exam flooding (DoS) | Exam interruption | Medium-High | Rate limits, bounded concurrency/timeouts, resource requests/limits, monitoring and recovery plan |

Risk ratings are preliminary and should be revisited when authentication, ingress, CI and the final application are integrated.

## Security requirements

### Application and examinations

- Use a modern password hashing function with per-password salts; never store plaintext or reversible password values.
- Use server-side sessions with secure, HTTP-only, SameSite cookies; rotate session identifiers after authentication and privilege changes; set expiry and logout invalidation.
- Enforce roles and resource ownership on the server for every route and database operation. Default to deny.
- Keep correct answers and grading logic out of student-facing API responses until release is authorized.
- Enforce exam publication state, open/close times and submission deadlines on the server using trusted time.
- Make submission idempotent and enforce one accepted submission per student/exam (or document an approved attempt policy); reject grade writes from student roles.
- Use parameterized SQL, validate request types/ranges/lengths server-side, escape rendered output, protect state-changing requests against CSRF, and return generic errors without secrets or SQL details.
- Rate-limit authentication and other abuse-sensitive operations; log security events without recording passwords, answer keys, session tokens or unnecessary student data.

### Kubernetes, database and supply chain

- Keep PostgreSQL on an internal ClusterIP service; allow TCP 5432 only from the application Pods that need it.
- Apply default-deny ingress/egress where compatible and verify NetworkPolicy enforcement in the selected CNI. Document required DNS/monitoring/backup exceptions before opening egress.
- Use a dedicated database account with only the permissions required by the application; separate schema migration/administration credentials from runtime credentials when the backend supports it.
- Store credentials in Kubernetes Secrets at minimum, never commit real values, enable cluster encryption at rest where supported, limit Secret read access with RBAC, and rotate credentials.
- Run containers as non-root with dropped capabilities, no service-account token unless required, read-only root filesystems where supported, resource bounds and patched images.
- Use persistent storage with restricted access, backup/restore procedures and tested recovery. A PVC alone is not a backup.
- Scan application dependencies and container images before release; track and remediate findings by severity. Use pinned digests for production releases.
- Terminate HTTPS at a maintained ingress/reverse proxy, redirect or reject insecure access, and protect TLS private keys as secrets.

## Assumptions and open decisions

- The current Flask application is an infrastructure prototype and has no complete login, role model, exam workflow or production data. Application security test results must wait for those features.
- Seed records are synthetic; do not load real student records into development or screenshots.
- Coordinate app Pod labels, namespace, service name, ports and DB configuration with Nada before deploying the NetworkPolicy.
- Coordinate runtime DB permissions and migration ownership with Haneen; do not grant the app superuser rights.
- Confirm backup destination/retention, exam attempt policy, audit-log retention and HTTPS ingress design with the team.
- Treat Minikube and classroom VM environments as development systems; do not claim production security or availability from local checks.

## Initial response priorities

1. Remove public database exposure and rotate any credential found in source, shell history, logs or committed manifests.
2. Contain unauthorized account or grade access; preserve logs and identify affected records.
3. Restore from a verified backup if data integrity/availability is affected; validate restored counts and integrity before reopening exams.
4. Record the incident, root cause, affected assets, remediation owner and retest evidence.
