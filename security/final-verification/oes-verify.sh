#!/usr/bin/env bash
# Run on examrush-vm with the shared kubeadm context. No migrations or account writes.
set -euo pipefail
mode=${1:-check}
case "$mode" in check|network) ;; *) echo "Use check or network"; exit 2;; esac
ctx=$(kubectl config current-context)
echo "$(date -u +%FT%TZ) context=$ctx"
k(){ kubectl --context="$ctx" -n examrush "$@"; }
[[ "$ctx" != minikube ]]
k get nodes examrush-vm oes-db-vm -L workload
k get pods -o wide
k get pvc examrush-db-data
k describe networkpolicy examrush-db-isolation
[[ $(k get pod examrush-db-0 -o jsonpath='{.spec.nodeName}') == oes-db-vm ]]
ip=$(k get service examrush-db -o jsonpath='{.spec.clusterIP}')
[[ "$ip" =~ ^[0-9.]+$ ]]
apps=$(k get pods -l app.kubernetes.io/name=examrush-app -o name)
[[ -n "$apps" ]]
image_path='jsonpath={.spec.containers[?(@.name=="examrush-app")].image}'
app_image=
positive(){
for pod in $apps; do
  [[ $(k get "$pod" -o jsonpath='{.spec.nodeName}') == examrush-vm ]]
  k wait --for=condition=Ready "$pod" --timeout=30s
  current=$(k get "$pod" -o "$image_path")
  [[ "$current" =~ ^examrush-app:k8s-v[0-9]+$ ]] || { echo "Unexpected app image: $current"; exit 1; }
  [[ -z "$app_image" || "$current" == "$app_image" ]] || { echo "Mixed app versions. Wait for rollout."; exit 1; }
  app_image=$current
  echo "$pod uses $app_image"
  k get "$pod" -o jsonpath='{.status.containerStatuses[0].imageID}{"\n"}'
  k exec -i "$pod" -c examrush-app -- python - "$ip" <<'PY'
import os, sys, socket, psycopg
e=os.environ
if socket.gethostbyname(e["DB_HOST"]) != sys.argv[1] or e["DB_PORT"]!="5432":
    raise SystemExit("Unexpected DB endpoint")
with psycopg.connect(host=e["DB_HOST"],port=e["DB_PORT"],dbname=e["DB_NAME"],user=e["DB_USER"],password=e["DB_PASSWORD"],connect_timeout=6) as db:
    db.execute("SET TRANSACTION READ ONLY")
    row=db.execute("""SELECT current_user,current_database(),
    has_column_privilege('public.exams','required_questions','SELECT'),
    has_column_privilege('public.exams','required_questions','INSERT'),
    has_column_privilege('public.exams','required_questions','UPDATE'),
    has_table_privilege('public.exams','DELETE'),
    rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls
    FROM pg_roles WHERE rolname=current_user""").fetchone()
    print("role, database, select/insert/update required_questions, delete exams, admin:",row)
    if row!=("examrush_user","examrush_db",True,True,False,False,False):
        raise SystemExit("Review runtime permissions")
    print("students, instructors, exams, questions:",db.execute("""SELECT
    (SELECT count(student_id) FROM students),(SELECT count(instructor_id) FROM instructors),
    (SELECT count(exam_id) FROM exams),(SELECT count(question_id) FROM questions)""").fetchone())
    print("Matching demo identities with recognized hash format out of 4:",db.execute("""
    WITH identities AS (
      SELECT email, password_hash, student_id::text AS who FROM students
      UNION ALL SELECT email,password_hash,instructor_name FROM instructors
    ), expected(email,who) AS (VALUES ('student1@test.invalid','STU0001'),
    ('student2@test.invalid','STU0002'),('instructor1@test.invalid','Test Instructor'),
    ('instructor2@test.invalid','Test Instructor 2'))
    SELECT count(*) FROM expected e WHERE
    (SELECT count(*) FROM identities i WHERE i.email=e.email)=1 AND EXISTS
    (SELECT FROM identities i WHERE i.email=e.email AND i.who=e.who
      AND i.password_hash ~ '^(scrypt|pbkdf2):')""").fetchone()[0])
PY
done
}
positive
[[ "$mode" == network ]] || exit 0
# Only this mode creates a disposable Pod. No Secret or API token is mounted.
probe=oes-deny-$(date +%s)-$$
k create -f - <<YAML
apiVersion: v1
kind: Pod
metadata:
  name: $probe
  labels:
    app.kubernetes.io/name: oes-deny-test
spec:
  restartPolicy: Never
  activeDeadlineSeconds: 100
  automountServiceAccountToken: false
  nodeSelector:
    kubernetes.io/hostname: examrush-vm
  tolerations:
    - {key: node-role.kubernetes.io/control-plane, operator: Exists, effect: NoSchedule}
  securityContext:
    runAsNonRoot: true
    runAsUser: 65534
    seccompProfile: {type: RuntimeDefault}
  containers:
    - name: test
      image: "$app_image"
      imagePullPolicy: Never
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true
        capabilities: {drop: ["ALL"]}
      command: ["python", "-B", "-c"]
      args:
        - |
          import socket
          for _ in range(2):
              try:
                  with socket.create_connection(('$ip',5432),5):
                      raise SystemExit('FAIL: unauthorized connection opened')
              except TimeoutError:
                  print('Unauthorized TCP connection timed out')
YAML
trap 'k delete pod "$probe" --ignore-not-found --wait=false' EXIT
for n in {1..45}; do
  phase=$(k get pod "$probe" -o jsonpath='{.status.phase}')
  case "$phase" in Succeeded|Failed) break;; esac
  sleep 2
done
k get pod "$probe" -o wide
k logs "$probe" --pod-running-timeout=5s
[[ "$phase" == Succeeded ]]
positive
echo "PASS: real app connected before and after the unauthorized Pod timed out"
