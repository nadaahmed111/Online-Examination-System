# Kubernetes PostgreSQL

These resources create a single PostgreSQL 18 primary for the local Kubernetes/Minikube deployment. Applications connect through the internal `ClusterIP` Service `examrush-db` in namespace `examrush`.

## Contract for application integration

- Namespace: `examrush`
- PostgreSQL Service: `examrush-db`, TCP `5432`
- Database: `examrush_db`
- Runtime database account: `examrush_user`
- The application should set `DB_HOST=examrush-db`, `DB_PASSWORD` from Secret key `POSTGRES_APP_PASSWORD`, and continue using its existing database name/user.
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

From the repository root, Kustomize generates the init ConfigMap directly from `database/k8s-init/00-create-app-role.sql`, `database/schema.sql`, `database/seed.sql` and `database/k8s-init/zz-grant-app-role.sql`. This avoids a second copy of the schema and seed data. The filenames keep role creation before schema creation and table grants after seeding.

```bash
minikube kubectl -- apply -k .
minikube kubectl -- -n examrush rollout status statefulset/examrush-db --timeout=5m
minikube kubectl -- -n examrush get statefulset,pods,service,pvc,networkpolicy
```

PostgreSQL 18 stores its cluster at `/var/lib/postgresql/18/docker`; the PVC is mounted at `/var/lib/postgresql`, matching the official image layout. The init SQL files are processed in lexical order on first initialization of an empty volume only. The `examrush_user` runtime role gets `SELECT` on only the three tables read by the current prototype. Schema owners and administrators must use the separate bootstrap account. Extend the app role through reviewed migrations as application needs grow.

The Secret must exist before the StatefulSet can become ready. The real Secret and the placeholder example are deliberately excluded from the Kustomize resource list. The example must never be copied unchanged into a live Secret.

## Connectivity and persistence checks

The database Service is internal; do not convert it to `NodePort` or `LoadBalancer`. After the app Deployment is integrated, verify it can resolve `examrush-db` and connect on TCP 5432. A temporary local port-forward can be used for an operator check, then stopped:

```bash
minikube kubectl -- -n examrush port-forward service/examrush-db 15432:5432
```

To verify storage, record a synthetic row count, delete only the PostgreSQL Pod (not its PVC), wait for the StatefulSet to recreate it, and compare the counts. Do not delete the PVC as part of this check. A PVC is not a backup; backup and restore remain separate required work.

## NetworkPolicy notes

The policy allows ingress on TCP 5432 from Pods labeled `app.kubernetes.io/name=examrush-app` in the `examrush` namespace. It allows database egress to CoreDNS on UDP and TCP 53. Restrict who can create or relabel Pods in the namespace, since the policy uses labels to identify clients.

Enforcement depends on the networking implementation installed in the cluster. The VM uses `kindest/kindnetd:v20260820-69b56db7`, which ran the built-in network policy controller during verification. Repeat the allowed and denied checks below when changing the network plugin or deploying to another cluster.

## Checkpoint verified on the VM

- Minikube `v1.39.0` runs Kubernetes `v1.37.0`; use `minikube kubectl --` because the installed standalone `kubectl` is `v1.35.11`.
- The `standard` storage class provisioned the 5 Gi PVC; the PostgreSQL StatefulSet reached `1/1 Ready`.
- A temporary app-labeled Pod connected through `examrush-db` using the non-superuser runtime role. It read 1,000 students, 5 exams and 50 questions.
- The database Pod was deleted and recreated without deleting its PVC. The same app-role connection returned the same counts.
- The app-labeled test Pod in `examrush` reached PostgreSQL through the Service on TCP 5432. A Pod without that label in the same namespace and a Pod with the same app label in another namespace both timed out.
- The database Pod resolved a Kubernetes Service name and opened a TCP connection to CoreDNS on port 53. Its connection to a temporary TCP listener on port 18080 timed out while a control Pod reached the same listener.
