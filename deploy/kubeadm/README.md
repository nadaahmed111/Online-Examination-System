# Two-node kubeadm database deployment

The overlay targets the Kubernetes v1.35.12 cluster reported by Nada. PostgreSQL runs on `oes-db-vm`. Nada owns Calico, the control plane and the application on `examrush-vm`. Wait for both nodes and Calico workloads to be Ready before applying the database configuration together.

## Fresh storage

From the control plane, verify the active context and hostname labels:

```bash
kubectl config current-context
kubectl get nodes -L kubernetes.io/hostname,workload
kubectl get pods -A -o wide
```

Confirm `oes-db-vm` has `workload=database`. On the worker, verify the existing directory, worker disk space, and available memory. Nada has already created the directory with UID and GID 999 and mode 700. For a fresh deployment, confirm the directory is empty.

```bash
df -h /mnt/oes-postgres
sudo stat -c '%u:%g %a %n' /mnt/oes-postgres
free -h
```

The static local PV and its claim use 2 GiB. The worker has a reported 6.6 GB free, so monitor the filesystem as images, logs and PostgreSQL WAL grow. A directory-backed PV does not enforce a disk quota. Keep backups off the worker. The retained volume stays tied to this worker. PostgreSQL requests 512 MiB of memory and has a 1 GiB limit. Confirm the worker has capacity after Calico starts. [Kubernetes local volumes](https://kubernetes.io/docs/concepts/storage/volumes/#local)

Create the namespace and database Secret using the [existing setup instructions](../../k8s/README.md), then apply the overlay on an agreed cluster with no existing `examrush-db-data` claim:

```bash
kubectl kustomize deploy/kubeadm
kubectl apply -k deploy/kubeadm
kubectl -n examrush rollout status statefulset/examrush-db --timeout=5m
kubectl -n examrush get pod,pvc -o wide
kubectl get pv examrush-db-local
```

Confirm the claim binds to `examrush-db-local` and `examrush-db-0` runs on `oes-db-vm`. Confirm Nada's app Pod uses the `app.kubernetes.io/name=examrush-app` label in the `examrush` namespace and runs on `examrush-vm`.

## Existing storage and reviewed grants

Keep a bound PVC and its storage class in place for permissions-only changes. Back up and verify a restore first, then apply pending schema migrations before applying the reviewed grant file directly to PostgreSQL. Initialization scripts execute when PostgreSQL initializes an empty data directory. For a move from an existing PVC to the local PV, agree on a backup/restore migration and cutover before applying this overlay.

```bash
kubectl -n examrush exec -i statefulset/examrush-db -c postgres -- \
  psql -X -v ON_ERROR_STOP=1 -U postgres -d examrush_db \
  < database/k8s-init/zz-grant-app-role.sql
```

The overlay reuses that same SQL from PR #13 for fresh provisioning.

## Shared-cluster verification

1. From the app Pod on `examrush-vm`, use its configured runtime credentials to connect to `examrush-db:5432` and run a read or a normal test workflow. Confirm both Pod locations with `kubectl -n examrush get pods -o wide`.
2. From a temporary unlabeled Pod on the same app node, try a TCP connection to the same Service with a short timeout. Repeat from a test namespace with the app label. Both should time out. Use the adjacent allowed request as a positive control so DNS and scheduling failures are distinguishable from a policy denial. Remove the temporary Pods after the check.
3. In the test database only, record an existing fixture ID or create a synthetic record through the application. With Nada's agreement, delete `examrush-db-0` while retaining the PVC. Wait for the new Pod to become Ready. Confirm its UID changed, its node and bound PV stayed the same, and the application still reads the same record.
4. Record the exact image used by each container with `kubectl -n examrush get pods -o jsonpath='{range .items[*]}{.metadata.name}{" "}{.status.containerStatuses[*].imageID}{"\n"}{end}'`. Scan each release digest and record high or critical findings, available fixes and dispositions in the [security report](../../security/security-report.md). Earlier results include 48 high findings for the app candidate and two critical PostgreSQL findings. The prior scan is evidence for those artifacts only.
