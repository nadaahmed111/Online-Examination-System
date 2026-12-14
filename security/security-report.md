# ExamRush Security Report — Initial Review

- **Review date:** 2026-12-09
- **Scope:** ExamRush prototype images and Kubernetes PostgreSQL infrastructure
- **Environment:** Local source checkout and the user's Ubuntu Minikube cluster; integrated web application not yet available

## Current findings

| ID | Severity | Finding | Status / next step |
|---|---|---|---|
| INFRA-01 | High | Kubernetes deployment did not exist in the repository, so storage, service exposure and database access boundaries were not yet defined. | Addressed on branch `feature/k8s-infra` with a single-replica StatefulSet, PVC, ClusterIP service, probes and NetworkPolicy. Deployment and persistence were verified on Minikube. |
| INFRA-02 | High | A shared database superuser would give the application unnecessary privileges. | The VM uses a separate application login with column-level reads for the prototype, authentication, and results. Answer-key reads, app table writes, and schema creation are denied. [PR #13](https://github.com/nadaahmed111/ExamRush/pull/13) records the grants for review. |
| APP-01 | High | The repository's Flask endpoint has no authentication or authorization and exposes aggregate data at `/`. | Open prototype limitation. Coordinate with Haneen before adding production routes; enforce role and ownership checks and test them when the integrated site is available. |
| APP-02 | High | Exam and answer-key access controls, server-side timing, submission idempotency and grade-write authorization are not implemented in the current prototype. | Open. Requirements are in `threat-model.md` and `security-checklist.md`; verify after backend integration. |
| OPS-01 | Medium-High | PVC persistence alone does not provide backup or recovery. | A backup restore on the VM succeeded before the Phase I database migration. The recurring backup location, retention, and owner still need to be agreed. |
| OPS-02 | Medium-High | Database Pod isolation depends on NetworkPolicy enforcement in the target cluster. | Verified on the VM with `kindest/kindnetd:v20260820-69b56db7`. Repeat the checks when changing clusters or network plugins. |

## Verification performed

- Repository prototype and SQL schema/seed scripts were reviewed.
- `kubectl kustomize .` rendered the local manifests and generated the SQL init ConfigMap from the canonical database files.
- `git diff --check` reported no whitespace errors.
- On the VM's Minikube v1.39.0 / Kubernetes v1.37.0 cluster, the PostgreSQL StatefulSet reached `1/1 Ready`; the default `standard` StorageClass bound the 5 Gi PVC.
- A temporary app-labeled Pod connected through the ClusterIP Service using `examrush_user`, confirmed it is not a superuser, and read 1,000 students, 5 exams and 50 questions.
- The PostgreSQL Pod was recreated without deleting its PVC; the app-role query returned the same counts afterward.
- The app-labeled Pod in `examrush` reached the database Service. An unrelated Pod in `examrush` and an app-labeled Pod in a different namespace timed out.
- The database Pod resolved a Kubernetes Service name and opened TCP to CoreDNS on port 53. A connection from the database Pod to a temporary TCP listener timed out, while a control Pod connected to the same listener.
- An app account connected through the Service after the permission update. A read-only demo confirmed 1,000 students, 5 exams, and 50 questions. The app role could not read answer keys, insert student rows, or create objects in the public schema.

## Dependency and image audit

The 2026-12-09 audit used [pip-audit 2.10.1](https://github.com/pypa/pip-audit) on the exact Python package inventory from the VM prototype image. It reported six distinct advisory IDs for `pip 25.0.1` across 12 installed packages. Some advisory rows were repeated in the feed. A disposable copy upgraded to `pip 26.3`, passed `pip check`, and returned zero known Python vulnerabilities on a repeat audit. The prototype image still contains `pip 25.0.1`.

[Trivy 0.77.0](https://github.com/aquasecurity/trivy/releases/tag/v0.77.0) scanned the prototype app image and the PostgreSQL 18 image exported from Minikube. The vulnerability database was updated on 2026-12-09 at 13:20 UTC. The values below are package/advisory matches reported by the scanner. A matched package does not by itself establish application reachability.

| Image | Critical | High | Medium | Low | Unknown | Critical or high matches with a listed fix |
|---|---:|---:|---:|---:|---:|---:|
| Prototype app (`sha256:d0dbe0a5484a…`) | 0 | 56 | 88 | 90 | 17 | 9 |
| PostgreSQL 18 on Minikube (`sha256:71351f08f4be…`) | 2 | 102 | 167 | 176 | 32 | 38 |

- **App image.** Rebuild from a patched Python base and upgrade the packaged pip version. Rescan the exact image digest and retest the app before changing the deployment.
- **PostgreSQL image.** Trivy flagged `libxml2` (`CVE-2026-6653`, no fixed version listed) and the Go runtime embedded in `gosu` (`CVE-2025-68121`, a fixed version is listed). Review upstream PostgreSQL image updates and affected package use. Scan a candidate replacement and verify database startup and recovery before updating the deployed image.
- **Scope.** No image replacement was performed. The authenticated app image and integrated web application are outside this scan. Repeat the image audit for the eventual release images.

## Phase II integration candidate, December 14

The isolated VM test used frontend/backend commit `f438d6b` (including Haneen’s `04780e0`), the patched app base, and a disposable `examrush_test` database with the reviewed runtime grants. See the [Kubernetes permissions guide](../k8s/README.md#permissions-and-authentication-handoff) for the functional results.

Trivy 0.77.0 scanned that test image (config ID `sha256:75c22a27b5f7a81d543b826cfe86509b65a9480a111ef55f9f2cb2f2a10b561e`) on December 14. It reported 0 critical, 48 high, 60 medium, 69 low, and 16 unknown package matches. Rebuild and scan the final release image from its reviewed Dockerfile after integration. The shared Kubernetes PostgreSQL image remains in use.

## Retest plan

1. Verify that Nada's deployed app uses the agreed label and can connect through the database Service. Repeat the policy checks on any new target cluster.
2. Agree on the scheduled backup destination, retention, and owner. Repeat a restore after changing the backup process.
3. After backend integration, verify the application controls documented in [the test plan](security-tests/README.md). Repeat dependency and image scans on the released artifacts.
