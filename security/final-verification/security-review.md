# OES Phase II | Kubernetes security and database verification

**Moaz · 16 December 2026 · Shared Kubernetes verification passed for the checks below**

Nada ran both verification modes on the shared cluster. Both application replicas connected to PostgreSQL before and after the unauthorized Pod timed out twice. The script reported PASS and deleted the test Pod. The result supports the tested ingress rule on the deployed k8s-v3 build.

| Shared check | Observed result |
|---|---|
| Runtime identity | examrush_user connected to examrush_db from both replicas |
| exams.required_questions | SELECT and INSERT allowed, UPDATE denied |
| Other restrictions | Exam DELETE denied. Superuser, role creation, database creation, replication and RLS bypass flags were all false. |
| Dataset | 1,000 students, 2 instructors, 5 exams and 50 questions |
| Demo accounts | Four expected identities matched with recognized hash formats. Login success requires a separate functional test. |
| Unauthorized Pod | oes-deny-1797427203-78435 on examrush-vm timed out twice on TCP 5432 and was deleted. |

**Source** — Nada’s terminal capture from examrush-vm. Both replicas reported the same image ID. It identifies the running application tested here. The separate local hardening build still needs deployment verification.

`sha256:1d75593b83b51af86dc202b7c75a11b5595a65b1c9d56e8c1eea0ff3539e9186`

![Shared cluster verification showing both replicas, two timeouts, database checks and cleanup](shared-k8s-v3.png)

[Integration snapshot 22a3b35](https://github.com/nadaahmed111/Online-Examination-System/tree/22a3b358ebbf3faa5738ddca7c92356eef87e1dc) · [Two-node infrastructure PR 26](https://github.com/nadaahmed111/Online-Examination-System/pull/26) · [Demo provisioning PR 28](https://github.com/nadaahmed111/Online-Examination-System/pull/28)

## 1. Evidence and scope

| Check | Evidence | Conclusion |
|---|---|---|
| Database ingress on Minikube | In examrush, an unrelated BusyBox Pod timed out on 10.104.153.113 port 5432. A Pod labeled app.kubernetes.io/name=examrush-app reached the same endpoint. | Local allow and deny checks passed. This tested TCP reachability only. |
| Local persistence | The 5 Gi standard PVC examrush-db-data remained bound. The replacement examrush-db-0 changed IP from 10.244.0.2 to 10.244.0.6. Row 1 still contained “Moaz Kubernetes Persistence Test”. | Local Pod recreation passed. |
| Shared persistence | Nada reported a bound 2 Gi claim and unchanged counts after Pod recreation. The baseline was 1,000 students, 1 instructor, 5 exams and 50 questions. | Team-reported pass before provisioning. Attach before and after evidence. |
| Shared availability | Nada reported app-to-database connectivity, scaling from one to two replicas and HTTP 200 with database connectivity after app recovery. | Team-reported pass. The separate deny test passed as shown above. |
| Candidate application | The [local smoke log](smoke-test.log) records login, exam and question management, publishing, student submission, results, analytics, export and logout. | Workflow passed with scoped grants on the local image pair. |
| Shared functional security | No shared results supplied for all four logins, ambiguous email, role spoofing, ownership, CSRF rejection or duplicate submission. | Pending. A successful request alone cannot demonstrate rejection. |

## 2. What the configuration protects

**Placement and storage.** The kubeadm overlay selects workload=database for PostgreSQL and binds the local PV to oes-db-vm at /mnt/oes-postgres. The application selects workload=app on examrush-vm. The 2 Gi ReadWriteOnce volume uses WaitForFirstConsumer and Retain. Nada reported UID/GID 999, mode 0700 and 6.6 GB free at preparation. Monitor actual filesystem space. A local volume depends on that worker. Pod recreation does not prove recovery from worker loss. Keep a separate backup and record a restore drill.

**Traffic.** The examrush-db ClusterIP provides TCP 5432. The examrush-db-isolation policy selects database Pods. Its ingress rule requires both the examrush namespace and the application label. Egress permits DNS over UDP/TCP 53 to kube-dns in kube-system. Review other policies for additive permissions. Restrict who can create or relabel Pods, since labels determine which Pods qualify. Confirm enforcement on Calico separately from local kindnet.

**Containers and secrets.** Both manifests disable automatic service account token mounting and privilege escalation. PostgreSQL runs as UID/GID 999 with a read-only root filesystem. The application uses POSTGRES_APP_PASSWORD from examrush-db-secret and a separate application Secret for session and AI credentials. Keep the administrative password outside the application. The reviewed ConfigMap sets COOKIE_SECURE=false. Enable it with HTTPS before any non-lab exposure. Verify the application runs as a non-root user before release.

## 3. Database authorization and migration 003

The reviewed database/permissions.sql and database/k8s-init/zz-grant-app-role.sql match. Earlier prototype restrictions changed to support grading and exam management. The following permissions are intended for examrush_user. The live checks above cover selected privileges. A complete comparison would also include inherited grants.

| Tables | Intended access |
|---|---|
| students, instructors | Read selected identifiers, names, email and password hashes for login. No account writes. |
| exams | Read and insert selected fields including required_questions. Update only status and is_published. No DELETE. |
| questions | Read including correct_answer for grading. Insert and edit selected fields. DELETE is allowed here. |
| exam_attempts | Read and insert selected fields. Update status only. |
| submissions, answers | Read and insert selected fields. No modification or deletion of recorded scores. |
| Sequences | USAGE on the five exam workflow sequences. No administrative role required. |

The application must enforce ownership and prevent answer-key disclosure to students. SQL column grants alone cannot distinguish two users sharing the same database login. The candidate smoke test confirmed question deletion was permitted while exam deletion, student updates, instructor insertion, score updates and schema creation were denied.

**Fresh storage.** The rendered setup includes required_questions in the schema and grants SELECT and INSERT on that column. Synthetic data and demo accounts are separate steps.

**Existing storage.** Check the target database and backup first. If the column or grants are missing, have the schema owner review and apply database/migrations/003_exam_question_count.sql and reconcile the full runtime grants. Recheck the role afterward. Never delete the PVC to trigger initialization. The older personal Minikube database lacked this column during the last check. Its state says nothing about the live shared schema.

### Local migration and authentication results | 16 December 2026

[PostgreSQL and authentication test output](migration-auth-verification.txt)

The local test used an isolated PostgreSQL 18 container with the earlier schema and synthetic seed data. A separate temporary database copy held the authentication fixtures. The shared cluster was unchanged.

| Check | Observed result |
|---|---|
| Migration 003 | The required_questions constraint rejected zero and accepted five in a rolled-back update. After the reviewed grants and migration 004, examrush_user retained SELECT and INSERT on that column. UPDATE remained denied. |
| Migration 004 | The seed had no submissions, so the test inserted a single timestamp fixture. Using the verified Etc/UTC setting preserved the instant and microseconds as 2026-12-05 16:15:19.404199+00. The restricted role could read it and the default remained CURRENT_TIMESTAMP. |
| Seed counts after fixture removal | 1,000 students, 1 instructor, 5 exams, 50 questions and 0 submissions. The shared cluster has a second instructor after provisioning. |
| Four local accounts | The Flask test client in examrush-app:k8s-v3-fixed logged in two students and two instructors using the restricted database role. Each profile and own-role exam list succeeded. The server ignored a conflicting requested role and rejected the opposite role's exam route with HTTP 403. |
| Rejection and logout | Missing CSRF tokens returned 400, incorrect passwords returned 401 and profiles returned 401 after logout. A duplicate email across both roles returned 401. |

The four application tests used the local hardened image. Browser sessions, shared-cluster authentication, per-exam ownership and duplicate submissions require separate evidence.

## 4. Demo account provisioning

Use database/scripts/setup_k8s_demo_accounts.py from PR 28 only in the confirmed synthetic examrush_db environment. Before execution, capture counts, relevant role grants and a backup reference. Confirm the two seed student IDs and instructor identities. The approved operator should inject DB_PASSWORD only for the provisioning process from the authorized secret source. Keep TEST_ACCOUNT_PASSWORD separate. Disable tracing, avoid credential output and close the temporary admin connection afterward.

The script updates STU0001, STU0002 and the seed instructor, then inserts or updates Test Instructor 2. It changes credential fields and can reset passwords on rerun. Run once unless a reset is intended. It contains no GRANT statements.

**Expected immediately afterward** — 1,000 students, **2 instructors**, 5 exams and 50 questions, assuming the reported baseline and no concurrent edits. Confirm four unique identities with hashed passwords, test all four logins, compare grants and verify unrelated records before functional tests create new data. A hash format check alone does not prove login.

## 5. Image audit · 15 December 2026

Counts represent Trivy package findings by severity. Multiple packages may share one CVE. These results describe local builds only.

| Image | Critical | High | Findings with a listed fix |
|---|---:|---:|---:|
| Application baseline | 0 | 48 | 1 |
| Application candidate | 0 | 47 | 0 |
| PostgreSQL 18 baseline | 2 | 102 | 38 |
| PostgreSQL candidate | 1 | 65 | 0 |

The application candidate checked dependencies and removed runtime pip. The database candidate upgraded distribution packages and replaced gosu with a rebuilt binary. The Go standard library finding CVE-2025-68121 disappeared from the candidate scan. **CVE-2026-6653 in libxml2 remained critical.** The scanner listed no patched version for the remaining candidate findings at scan time. They remain open. See the [package inventory](findings.csv) for image IDs, versions and fixed-version fields.

### Local v3 follow-up · 16 December 2026

The [integration update](https://github.com/nadaahmed111/Online-Examination-System/commit/a8b6130) specifies examrush-app:k8s-v3. The local baseline showed 52 high and zero critical package findings. A clean rebuild refreshed operating system packages and removed pip after dependency validation. The local candidate showed 49 high and zero critical findings. The three findings with listed fixes disappeared. Trivy warned about third-party SBOM accuracy. Imports and Gunicorn configuration passed locally. The CSV above covers the earlier December 15 scans only.

The shared screenshot covers the deployed k8s-v3 image. Capture the PostgreSQL image ID, rescan both deployed builds, and repeat the checks after the hardening PR is deployed. Record outstanding risks and review available patches.

## 6. Shared verification and evidence capture

Run from the authorized control-plane terminal on examrush-vm. Confirm the intended cluster and namespace before executing the [verification script](oes-verify.sh). The first mode performs read-only queries through the application Pods. The second also creates a temporary Pod without the application label on the application node, then requests its deletion. It requires the locally cached image detected from the running app Pods (examrush-app:k8s-v3 in the updated manifest) and permission to create and delete the test Pod.

~~~bash
kubectl config current-context
kubectl get nodes -o wide
kubectl -n examrush get pods -o custom-columns=NAME:.metadata.name,IMAGE:.status.containerStatuses[*].imageID
bash oes-verify.sh check
bash oes-verify.sh network
~~~

Capture these results with timestamps. Keep credentials, password hashes, tokens, personal information and Secret contents out of screenshots.

- [ ] **01 Storage** — both node names, bound 2 Gi claim, replacement DB Pod UID and dataset counts before and after recreation. Use Nada’s existing evidence to avoid another interruption.
- [x] **02 Access** — both replicas returned the expected runtime identity and selected privileges.
- [x] **03 Ingress** — authorized connections succeeded around two unauthorized timeouts. Pod cleanup confirmed.
- [x] **04 Accounts** — four identities, hash formats and post-provisioning counts matched.
- [ ] **05 Shared functional tests** — collect login and authorization results separately from the database checks.
- [ ] **06 Images** — archive scans for deployed builds and review remaining findings.
- [ ] **07 Closeout** — confirm temporary admin access ended. Document egress testing separately if performed.

The verification script reads selected permissions and counts. Network mode also creates and deletes one temporary Pod. It does not change the database.
