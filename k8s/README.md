# Kubernetes PostgreSQL

These resources create a single PostgreSQL 18 primary for the local Kubernetes/Minikube deployment. Applications connect through the internal `ClusterIP` Service `examrush-db` in namespace `examrush`.

## Contract for application integration

- Namespace: `examrush`
- PostgreSQL Service: `examrush-db`, TCP `5432`
- Database: `examrush_db`
- Runtime database account: `examrush_user`
- Use `envFrom.configMapRef.name: examrush-app-db-config` in the app container for `DB_HOST`, `DB_PORT`, `DB_NAME`, and `DB_USER`. Set `DB_PASSWORD` from key `POSTGRES_APP_PASSWORD` in `examrush-db-secret`. The current Flask prototype reads `DB_HOST` and `DB_PASSWORD` and uses fixed defaults for the port, database name, and username.
- The StatefulSet bootstrap account is `postgres`; its password is Secret key `POSTGRES_PASSWORD`. It is for administration only and must not be given to the application.
- The NetworkPolicy expects Nada's application Pods to use label `app.kubernetes.io/name: examrush-app` in this namespace. Coordinate that label before deployment.

## Prepare the cluster and credentials

Use the intended Minikube profile and make sure its storage provisioner is enabled. Check that the current context is the class/dev cluster before applying resources:

```bash
minikube kubectl -- config current-context
minikube kubectl -- get storageclass
```

Create the namespace first, then create two independent random passwords in a real Secret. Do not apply `secret.example.yaml`; it contains placeholders only. For a local lab, enter credentials without echo and avoid putting password values directly in shell history:

```bash
minikube kubectl -- apply -f k8s/namespace.yaml
read -rsp 'PostgreSQL admin password: ' PG_ADMIN_PASSWORD; printf '\n'
read -rsp 'ExamRush app password: ' PG_APP_PASSWORD; printf '\n'
minikube kubectl -- -n examrush create secret generic examrush-db-secret \
  --from-literal=POSTGRES_PASSWORD="$PG_ADMIN_PASSWORD" \
  --from-literal=POSTGRES_APP_PASSWORD="$PG_APP_PASSWORD" \
  --dry-run=client -o yaml | minikube kubectl -- apply -f -
unset PG_ADMIN_PASSWORD PG_APP_PASSWORD
```

For a shared or production cluster, use the team's approved external Secret manager and enable encryption at rest; environment-backed Kubernetes Secrets are a minimum development setup.

## Apply and inspect

From the repository root, Kustomize generates the init ConfigMap from `database/k8s-init/00-create-app-role.sql`, `database/schema.sql`, `database/seed.sql`, and `database/k8s-init/zz-grant-app-role.sql`. A new volume gets the shared schema and normal seed in that order. Normal initialization contains no synthetic data.

```bash
minikube kubectl -- apply -k .
minikube kubectl -- -n examrush rollout status statefulset/examrush-db --timeout=5m
minikube kubectl -- -n examrush get statefulset,pods,service,pvc,networkpolicy
```

PostgreSQL 18 stores its cluster at `/var/lib/postgresql/18/docker`. The PVC is mounted at `/var/lib/postgresql`, matching the official image layout. PostgreSQL runs the init SQL files in lexical order the first time it initializes an empty volume. The runtime login is `examrush_user`. Use the separate bootstrap account for schema administration.

The Secret must exist before the StatefulSet can become ready. The real Secret and the placeholder example are deliberately excluded from the Kustomize resource list. The example must never be copied unchanged into a live Secret.

## Load the optional synthetic dataset

Run this from the repository root after the test database is ready and on the updated schema. Use the Kubernetes context for the dedicated test deployment. VM, Compose, Kubernetes, and hybrid deployments can use the same `database/test_seed.sql` fixture. Its credentials are placeholders and cannot be used to log in.

```bash
minikube kubectl -- -n examrush exec -i examrush-db-0 -- \
  psql -X -v ON_ERROR_STOP=1 -U postgres -d examrush_db < database/test_seed.sql
```

A fresh database with the fixture contains 1 instructor, 1,000 students, 5 draft exams, and 50 questions. Use fresh test data for comparable performance measurements across deployments.

## Upgrade an existing Phase I volume

The PostgreSQL entrypoint runs initialization scripts when the data directory is empty. Applying a ConfigMap or recreating the Pod leaves the existing schema on the PVC. Use Haneen’s [database development guide](../docs/database_development.md) to identify the source schema and which migrations remain.

1. Pause application writes during the upgrade. Record key row counts and representative records. Back up the database outside the PVC, restrict access to the dump, and verify it by restoring it into a disposable database.

   ```bash
   umask 077
   backup=$(mktemp /var/tmp/examrush-before-upgrade.XXXXXX)
   minikube kubectl -- -n examrush exec examrush-db-0 -- \
     pg_dump -U postgres -Fc examrush_db > "$backup"
   ```

2. For the original Phase I schema, run `001` followed by `002`. Each file manages its own transaction. If `001` succeeds and `002` fails, resolve the error and resume at `002`. A database initialized with the updated `schema.sql` already includes both changes.

   ```bash
   minikube kubectl -- -n examrush exec -i examrush-db-0 -- \
     psql -X -v ON_ERROR_STOP=1 -U postgres -d examrush_db \
     < database/migrations/001_extend_schema.sql &&
   minikube kubectl -- -n examrush exec -i examrush-db-0 -- \
     psql -X -v ON_ERROR_STOP=1 -U postgres -d examrush_db \
     < database/migrations/002_update_exam_indexes.sql
   ```

3. Compare the recorded rows and counts, check that `instructors` and `exam_attempts` exist, and verify the prototype can still connect through the Service before resuming application writes. Keep the PVC throughout the upgrade.

## Permissions and authentication handoff

The Phase II runtime grants are in `database/k8s-init/zz-grant-app-role.sql`. The same grant file can be used in native, Compose, and Kubernetes deployments with the shared schema. The backend keeps the `examrush_user` login and uses the grants below.

| Area | Runtime access |
| --- | --- |
| Accounts | Read the identity and password hash fields needed by the backend. Provision test accounts separately as an administrator. |
| Exam and question management | Insert authoring fields. Update exam publication fields and editable question fields. Delete questions through the owner-checked draft route. |
| Attempts and submissions | Create attempts and update their status. Insert submissions and answers. |
| Grading and reports | Read the required answer key and result columns on the server. Use only the five sequences needed by the runtime inserts. |

The shared database login does not represent individual students or instructors. The backend enforces ownership, draft state, and role on the request. The student question response excludes correct answers.

On an existing volume with the updated Stage 1 schema, run the same grant file that a fresh deployment uses. It removes earlier table-wide grants and installs the reviewed set in one transaction. Verify that the app login does not own tables or inherit administrative privileges.

```bash
minikube kubectl -- -n examrush exec -i examrush-db-0 -- \
  psql -X -v ON_ERROR_STOP=1 -U postgres -d examrush_db \
  < database/k8s-init/zz-grant-app-role.sql
```

For the authenticated app deployment, supply a shared `SECRET_KEY` across replicas from an application Secret. Keep `COOKIE_SECURE=true` on HTTPS. For an HTTP-only local demo, use `COOKIE_SECURE=false` so the browser can retain the session cookie.

Use `examrush_test` for integration and `examrush_db` for the regular deployment. Load `database/test_seed.sql` into the dedicated test database, then run Haneen’s test-account provisioner as an administrator with `ALLOW_TEST_ACCOUNTS=true` and a test-only password. The app login cannot write to the account tables.

On December 14, the integrated ref `f438d6b`, which contains Haneen’s `04780e0`, passed an isolated Docker test with PostgreSQL 18 and `examrush_test`. The workflow covered both roles logging in, exam creation, question edit and deletion, publishing, attempts, submission and grading, reports, analytics, and CSV export. ACL checks denied exam deletion, account writes, submitted-score updates, and schema creation. Shared Kubernetes rollout and two-node tests are pending.

Use the same `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` contract across deployment models. Set `DB_HOST` to the actual database endpoint for each environment. VM and Compose should also use a separate administrator for schema updates and a restricted runtime role. Coordinate database network access and TLS for hybrid deployment with Toumas.

## Connectivity and persistence checks

The database Service is internal; do not convert it to `NodePort` or `LoadBalancer`. After the app Deployment is integrated, verify it can resolve `examrush-db` and connect on TCP 5432. A temporary local port-forward can be used for an operator check, then stopped:

```bash
minikube kubectl -- -n examrush port-forward service/examrush-db 15432:5432
```

To verify storage, record a synthetic row count, delete only the PostgreSQL Pod (not its PVC), wait for the StatefulSet to recreate it, and compare the counts. Do not delete the PVC as part of this check. A PVC is not a backup; backup and restore remain separate required work.

## NetworkPolicy notes

The policy allows ingress on TCP 5432 from Pods labeled `app.kubernetes.io/name=examrush-app` in the `examrush` namespace. It allows database egress to CoreDNS on UDP and TCP 53. Restrict who can create or relabel Pods in the namespace, since the policy uses labels to identify clients.

Enforcement depends on the networking implementation installed in the cluster. The VM uses `kindest/kindnetd:v20260820-69b56db7`, which ran the built-in network policy controller during verification. Repeat the allowed and denied checks below when changing the network plugin or deploying to another cluster.

## ConfigMap incident during the isolated migration test

On December 5, 2026, a Windows file writer saved rendered Kustomize output with CRLF endings. The namespace rewrite used an end-of-line match. The carriage returns prevented the match, so an apply intended for a disposable namespace updated `examrush-db-init` and created `examrush-app-db-config` in the existing `examrush` namespace.

We restored the original init ConfigMap and removed the new app ConfigMap before retrying. The database Pod stayed ready with zero restarts, the PVC stayed bound, and the data still contained 1,000 students, 5 exams, and 50 questions. No SQL ran during the unintended apply. The isolated migration test passed on retry, before the planned database upgrade.

Git now checks out tracked text files with LF through `.gitattributes`. Generated YAML is outside that rule. For an isolated test, normalize rendered output before rewriting it, for example with `sed 's/\r$//'` on the Ubuntu VM. Before applying, check that the Namespace object name, every resource namespace, and the NetworkPolicy namespace selector all use the disposable namespace. Abort if they still reference `examrush`. Pass the intended context and namespace explicitly to `kubectl apply`. The namespace flag checks namespaced objects, so explicitly checking the cluster-scoped Namespace object is still necessary.

## Checkpoints verified on the VM

- Minikube `v1.39.0` runs Kubernetes `v1.37.0`; use `minikube kubectl --` because the installed standalone `kubectl` is `v1.35.11`.
- The `standard` storage class provisioned the 5 Gi PVC; the PostgreSQL StatefulSet reached `1/1 Ready`.
- A temporary app-labeled Pod connected through `examrush-db` using the non-superuser runtime role. It read 1,000 students, 5 exams and 50 questions.
- The database Pod was deleted and recreated without deleting its PVC. The same app-role connection returned the same counts.
- The app-labeled test Pod in `examrush` reached PostgreSQL through the Service on TCP 5432. A Pod without that label in the same namespace and a Pod with the same app label in another namespace both timed out.
- The database Pod resolved a Kubernetes Service name and opened a TCP connection to CoreDNS on port 53. Its connection to a temporary TCP listener on port 18080 timed out while a control Pod reached the same listener.
- A disposable deployment initialized with the updated schema and zero synthetic rows. Loading `test_seed.sql` twice yielded one instructor, 1,000 students, 5 exams, and 50 questions after both runs.
- A disposable Phase I backup restored and migrated successfully. A sample submission and answer survived both migrations and Pod recreation on the same PVC.
- On the existing VM deployment, a backup restore and migration rehearsal passed before the two migrations were applied to the existing database. The counts remained at 1,000 students, 5 exams, and 50 questions on the same PVC. An app-labeled Job used the ConfigMap and Secret to connect through the Service as `examrush_user`.
