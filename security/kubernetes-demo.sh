#!/usr/bin/env bash
set -euo pipefail

k() {
  minikube -p minikube kubectl -- --context=minikube --request-timeout=15s -n examrush "$@"
}

printf '\n=== PostgreSQL deployment and storage ===\n'
k get statefulset examrush-db
k get pod examrush-db-0
k get service examrush-db
k get pvc examrush-db-data

printf '\n=== Database NetworkPolicy ===\n'
k describe networkpolicy examrush-db-isolation

printf '\n=== Read-only demonstration as the app role ===\n'
k exec -i examrush-db-0 -- sh -c '
  export PGPASSWORD="$POSTGRES_APP_PASSWORD"
  exec psql -X --pset pager=off -v ON_ERROR_STOP=1 -h 127.0.0.1 -U examrush_user -d examrush_db
' <<'SQL'
SELECT current_user AS db_role,
       (SELECT count(*) FROM students) AS students,
       (SELECT count(*) FROM exams) AS exams,
       (SELECT count(*) FROM questions) AS questions;

SELECT has_column_privilege(current_user, 'public.questions', 'correct_answer', 'SELECT') AS can_read_answer_keys,
       has_any_column_privilege(current_user, 'public.students', 'INSERT') AS can_insert_students,
       has_schema_privilege(current_user, 'public', 'CREATE') AS can_create_in_schema;
SQL
