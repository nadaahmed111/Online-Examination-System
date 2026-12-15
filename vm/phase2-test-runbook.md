# Phase II two-VM test runbook (PR #14)

This runbook covers the review items for PR #14: both deployment modes on two connected VMs, the integrated app, the PR #13 grants on `examrush_test`, Gemini configuration, an HTTPS URL for integration testing, and the end-to-end checks. Read [two-vm.md](two-vm.md) first for TLS, `pg_hba.conf` and firewall details.

Replace these placeholders everywhere:

| Placeholder | Meaning |
| --- | --- |
| `APP_VM_IP` | Private address of the application VM (`hostname -I`) |
| `DB_VM_IP` | Private address of the database VM |
| `DB_DNS` | Database name in the PostgreSQL certificate, e.g. `examrush-db.internal` |

> **Data safety.** Never run `docker compose down -v`, `docker volume rm` or `dropdb` during this test. Always pass the same `-p` project name to Compose, because the project name is part of the volume name. Take the backups in step 2 before changing anything.

## 1. Get the integrated code on both VMs

```bash
cd ~/ExamRush
git status --short            # commit or stash local work first
git fetch origin
git switch feature/vm-docker-integration
git pull --ff-only origin feature/vm-docker-integration
git merge --no-edit origin/integration/phase2-k8s-final   # final integrated app, includes PR #27 and PR #28
grep -c "@app.route" app/app.py   # integrated app has 30+ routes, the prototype had 1
```

## 2. Back up before testing (DB VM)

Check what exists first and record the output in the PR:

```bash
docker volume ls
sudo -u postgres psql -lqt | cut -d'|' -f1 | grep -w examrush   # native databases
```

Native PostgreSQL:

```bash
sudo install -d -o postgres -m 0700 /var/lib/postgresql/backups
sudo -u postgres pg_dump -Fc -d examrush_test -f /var/lib/postgresql/backups/examrush_test-$(date +%F-%H%M).dump
sudo -u postgres pg_dump -Fc -d examrush_db   -f /var/lib/postgresql/backups/examrush_db-$(date +%F-%H%M).dump   # if it exists
```

Compose database (use the project name that owns the existing volume):

```bash
mkdir -p ~/backups
sudo docker compose -p examrush-omar-db --env-file docker/.env.db -f docker/compose.db.yaml \
  exec -T -u postgres db pg_dump -Fc -d examrush_test > ~/backups/examrush_test-compose-$(date +%F-%H%M).dump
ls -lh ~/backups /var/lib/postgresql/backups
```

## 3. Apply the migration and the grants to `examrush_test` (DB VM)

Always use this order. The grant file refers to `exams.required_questions`, which migration 003 creates. On a database without that column, the grant file fails with `column "required_questions" of relation "exams" does not exist`. It runs in one transaction, so a failed run changes nothing.

| Order | New database | Existing database |
| --- | --- | --- |
| 1 | `00-create-app-role.sql` | Back up (step 2) |
| 2 | `schema.sql` (already has the migration 003 column) | `003_exam_question_count.sql` |
| 3 | `seed.sql`, then `test_seed.sql` on a test database | `zz-grant-app-role.sql` |
| 4 | `zz-grant-app-role.sql` | Run the privilege check below |
| 5 | Run the privilege check below | Start the new app version |

A new Compose volume runs the role, schema, seed and grant files by itself. Load `test_seed.sql` after startup. Existing databases must already have the earlier Phase II migrations (001 and 002).

### 3.1 Migration 003 (existing databases only)

```bash
# Native
sudo -u postgres psql -X -v ON_ERROR_STOP=1 -d examrush_test < database/migrations/003_exam_question_count.sql

# Compose
sudo docker compose -p examrush-omar-db --env-file docker/.env.db -f docker/compose.db.yaml \
  exec -T -u postgres db psql -X -v ON_ERROR_STOP=1 -d examrush_test < database/migrations/003_exam_question_count.sql
```

The migration adds one nullable column and its grants. It can be re-applied safely.

### 3.2 Grants (all databases)

The reviewed grant file is `database/k8s-init/zz-grant-app-role.sql`. It runs in one transaction and can be re-applied safely. It expects the Phase II schema (`instructors` and `exam_attempts` tables).

```bash
# Native
sudo -u postgres psql -X -v ON_ERROR_STOP=1 -d examrush_test -c '\dt'
sudo -u postgres psql -X -v ON_ERROR_STOP=1 -d examrush_test < database/k8s-init/zz-grant-app-role.sql

# Compose
sudo docker compose -p examrush-omar-db --env-file docker/.env.db -f docker/compose.db.yaml \
  exec -T -u postgres db psql -X -v ON_ERROR_STOP=1 -d examrush_test < database/k8s-init/zz-grant-app-role.sql
```

Verify that the runtime role is restricted (run in `psql -d examrush_test` as `postgres`):

```sql
SELECT has_table_privilege('examrush_user','public.exams','DELETE')        AS can_delete_exams,      -- f
       has_table_privilege('examrush_user','public.students','INSERT')     AS can_insert_students,   -- f
       has_column_privilege('examrush_user','public.questions','correct_answer','SELECT') AS reads_key, -- t (needed for grading)
       has_schema_privilege('examrush_user','public','CREATE')             AS can_create;            -- f
```

If the test accounts are not there yet, load `database/test_seed.sql` and run `database/scripts/setup_test_accounts.py` as described in [two-vm.md](two-vm.md#shared-test-database).

### 3.3 Test a restore

Restore into a separate database and never over `examrush_test`. Choose a name that does not exist yet.

```bash
# Native
sudo -u postgres createdb examrush_restore_test
sudo -u postgres pg_restore --exit-on-error --single-transaction -d examrush_restore_test BACKUP_FILE

# Compose
DB="sudo docker compose -p examrush-omar-db --env-file docker/.env.db -f docker/compose.db.yaml exec -T -u postgres db"
$DB createdb examrush_restore_test
$DB pg_restore --exit-on-error --single-transaction -d examrush_restore_test < BACKUP_FILE
```

Compare row counts and content with the source database, then run the privilege check on the restored copy. The dump holds table privileges but not roles, so on another server create `examrush_user` first.

## 4. Gemini configuration (app VM)

`GEMINI_API_KEY` and `GEMINI_MODEL` are now passed by `docker/compose.app.yaml` and `docker/compose.yaml`, and listed empty in `docker/.env.app.example`, `docker/.env.example` and `vm/app.env.example`. Put real values only in the private files, which Git ignores:

* Native: `/etc/examrush/app.env` (mode `0600`)
* Compose: `docker/.env.app` (mode `0600`)

Without a key the app still runs and `/api/chatbot` returns 503. Check before committing:

```bash
git status --short          # .env.app, .env.db and app.env must not appear
git diff --cached | grep -iE "AIza|GEMINI_API_KEY=.+" && echo "STOP: key staged"
```

## 5. Run each mode (one at a time on the same ports)

Notes from the two-VM run:

* Native: the `examrush` service account must be able to read the CA file, so create the directory with `sudo install -d -o root -g examrush -m 0750 /etc/examrush`. Keep `app.env` at `0600 root:root` (systemd reads it) and `db-ca.crt` at `0644`. Map `DB_DNS` to `DB_VM_IP` in `/etc/hosts` on the app VM if there is no private DNS.
* Compose: containers do not use the app VM's `/etc/hosts`. Without private DNS, keep a local override outside the repository and add it to every app command with a second `-f`:

```yaml
services:
  app:
    extra_hosts:
      - "DB_DNS:DB_VM_IP"
```

* Snap Docker may not be able to read bind mounts outside the home directory. Keep the Compose copies of the CA file and `DB_TLS_DIR` in a private directory under `$HOME`.
* For the native database, stop the Compose database first, and the other way round. Both publish `DB_VM_IP:5432`.

Native app on the app VM (follow [README.md](README.md#install-the-app-services), then):

```bash
sudo rsync -r --delete app/ /opt/examrush/app/
sudo /opt/examrush/.venv/bin/pip install -r /opt/examrush/app/requirements.txt
sudo systemctl restart examrush && sudo systemctl status examrush --no-pager
curl -fsS http://127.0.0.1:8080/portal/login >/dev/null && echo NATIVE_OK
```

Compose app on the app VM:

```bash
sudo systemctl stop examrush nginx     # free the port if you reuse 8080
sudo docker compose -p examrush-omar-app --env-file docker/.env.app -f docker/compose.app.yaml up -d --build --wait
curl -fsS http://127.0.0.1:8080/portal/login >/dev/null && echo COMPOSE_OK
```

## 6. Secure browser URL for Khadija

The listeners stay on the app VM's loopback. A Cloudflare quick tunnel gives a trusted HTTPS URL without opening ports or owning a domain:

```bash
curl -fL -o /tmp/cloudflared.deb https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i /tmp/cloudflared.deb
cloudflared tunnel --url http://127.0.0.1:8080
```

Share the printed `https://<random>.trycloudflare.com/portal/login` URL and the test credentials through the team's approved channel. Keep `COOKIE_SECURE=true`. The URL changes every time the tunnel restarts, and the tunnel stops when the command stops. Run it inside `tmux` or `screen` while testing. A named Cloudflare tunnel or a domain with Let's Encrypt is the longer-term option.

## 7. Verify

Run from the app VM (or any machine with the HTTPS URL):

```bash
python3 -m pip install --user requests
python3 tests/deploy_smoke.py http://127.0.0.1:8080 'TEST_ACCOUNT_PASSWORD'
python3 tests/deploy_smoke.py https://<random>.trycloudflare.com 'TEST_ACCOUNT_PASSWORD'
```

The script runs 25 checks: login (both roles), role assignment, the 200-question limit, blocking of incomplete exams, exam creation, questions, publishing, student start, hidden answer key, submission, automatic grading, double-submit blocking, role separation, submissions, analytics, performance, CSV export and the assistant endpoint. It prints the new `EXAM_ID`. Each run creates one exam with a unique title. Over loopback HTTP the script sends the `Secure` session cookie itself, so keep `COOKIE_SECURE=true`.

Confirm that the database session is remote and uses TLS. The app opens a connection per request, so check with the same settings from the app VM (`sudo apt install postgresql-client` if needed):

```bash
psql "host=DB_DNS port=5432 dbname=examrush_test user=examrush_user sslmode=verify-full sslrootcert=/etc/examrush/db-ca.crt" \
  -c "SELECT current_user, current_database(), host(inet_client_addr()) AS client_ip, ssl, version FROM pg_stat_ssl WHERE pid = pg_backend_pid();"
# expect examrush_user | examrush_test | APP_VM_IP | t | TLSv1.3
```

For the Compose app, run the same check from inside the container:

```bash
sudo docker compose -p examrush-omar-app --env-file docker/.env.app -f docker/compose.app.yaml exec app python -c "
import os, psycopg
with psycopg.connect(host=os.environ['DB_HOST'], port=os.environ['DB_PORT'], dbname=os.environ['DB_NAME'], user=os.environ['DB_USER'], password=os.environ['DB_PASSWORD']) as c:
    print(c.execute('SELECT current_user, host(inet_client_addr()), ssl, version FROM pg_stat_ssl WHERE pid = pg_backend_pid()').fetchone())"
```

Check persistence by restarting the database, then reading the same exam:

```bash
# DB VM, native
sudo systemctl restart postgresql@18-main
# DB VM, Compose (same project name, the volume is kept)
sudo docker compose -p examrush-omar-db --env-file docker/.env.db -f docker/compose.db.yaml up -d --force-recreate --wait
sudo docker volume ls        # same volume name as before

# DB VM, native
sudo -u postgres psql -d examrush_test -c "SELECT exam_id, title, status FROM exams WHERE exam_id = EXAM_ID;"
# DB VM, Compose (the command above would read the native cluster instead)
sudo docker compose -p examrush-omar-db --env-file docker/.env.db -f docker/compose.db.yaml \
  exec -T -u postgres db psql -d examrush_test -c "SELECT exam_id, title, status FROM exams WHERE exam_id = EXAM_ID;"
```

Then sign in as the instructor in the browser and open the same exam.

## Results (December 15 and 16, 2026)

Two Ubuntu 26.04.1 VMware guests on a private host-only network: app VM `192.168.52.128`, database VM `192.168.52.129`. PostgreSQL 18.7, Docker 29, Compose 2.40.3. The tested application is `integration/phase2-k8s-final` at `8162228` (includes PR #27 and PR #28), merged into this branch as `218a808`. Each mode uses its own `examrush_test` database with migration 003 applied.

| Check | Native VM | Docker Compose |
| --- | --- | --- |
| App to DB over TLS | `examrush_user` from `192.168.52.128`, TLSv1.3 | `examrush_user` from `192.168.52.128`, TLSv1.3 |
| Migration 003 and grants | Applied after backup, row counts unchanged | Applied after backup, row counts unchanged |
| Student and instructor login | Passed | Passed |
| Exam creation, question limit and publishing | Passed, exam ID 8 | Passed, exam ID 13 |
| Submission and grading | Passed, 2/3 | Passed, 2/3 |
| Reports (analytics, performance, CSV) | Passed | Passed |
| `deploy_smoke.py` | 25/25 | 25/25 |
| Gemini assistant (`gemini-3.5-flash-lite`) | 8/8 | 8/8 |
| Restore into `examrush_restore_test` | Matched the source | Matched the source |
| Persistence | Exam 8 readable after restarting PostgreSQL | Exam 13 readable after `up -d --force-recreate`, same volume `examrush-omar-db_examrush_pgdata_remote` |
| HTTPS URL for frontend testing | Not run | 25/25 through a Cloudflare quick tunnel, `COOKIE_SECURE=true` |
| Original volume | `docker_examrush_pgdata` kept | `docker_examrush_pgdata` kept |

Assistant checks: requests without a signed-in session were rejected. Student and instructor help questions, paraphrases and an Arabic question were answered. A request for an exam answer and an unrelated request were refused. With the key configured, `deploy_smoke.py` still passed 25/25 in both modes.

Restore checks: in each mode, a `pg_dump -Fc` backup was restored into a separate database. Row counts for seven tables, a checksum of the students, exams, questions, submissions and answers, the constraint and index counts, and the `examrush_user` privilege check all matched the expected values. The pre-migration backups were also restored to confirm the order in step 3: the grant file failed before migration 003 and succeeded after it.

The tests ran on the VMs above, not on the team's Kubernetes VMs.
