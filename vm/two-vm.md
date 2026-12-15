# Phase II deployment on two VMs

Use one VM for the integrated Flask application and one for PostgreSQL 18. The two machines need a private network path from the application VM to TCP 5432 on the database VM. The browser uses the application origin for both the frontend and API.

Before deploying, confirm the private address of each VM and choose a database DNS name covered by the PostgreSQL server certificate. Record which address the database actually sees from the app. Verify routing and port access from the app VM, including from the app container when using Docker. Keep any existing data volume and back it up before changes.

## Shared test database

Use `examrush_test` for integration and `examrush_db` for regular deployment. Use the latest integrated application from PR #18 and the reviewed Phase II grant file from PR #13. The shared files are `database/schema.sql`, `database/seed.sql`, `database/test_seed.sql`, and `database/k8s-init/zz-grant-app-role.sql`. On an existing database, check the current schema and backup before applying the pending migrations or grants. Init scripts run the first time a new Docker volume is initialized.

Provision the synthetic accounts on `examrush_test` as a test database administrator after loading `test_seed.sql`. Use Haneen’s `database/scripts/setup_test_accounts.py` with `ALLOW_TEST_ACCOUNTS=true`, `DB_NAME=examrush_test`, and a test-only password. The application logs in as `examrush_user`. Give the frontend tester the web origin and synthetic account credentials through the team’s approved channel.

For native setup, load `schema.sql` and the seed files in separate `psql` invocations with `-v ON_ERROR_STOP=1`. The schema dump clears the session search path. A fresh session restores the search path expected by `test_seed.sql`. For Compose, the image runs each mounted initialization file in its own session. Load the optional test seed after startup, for example:

```bash
sudo docker compose -p examrush-omar-db --env-file docker/.env.db -f docker/compose.db.yaml \
  exec -T -u postgres db psql -X -v ON_ERROR_STOP=1 -d examrush_test < database/test_seed.sql
```

## Native PostgreSQL on the database VM

Configure PostgreSQL to listen on its private interface and to use TLS with a certificate matching the app's `DB_HOST`. In `pg_hba.conf`, use a `hostssl` rule for the selected database and `examrush_user` from the application source address only, with `scram-sha-256` authentication. Review rule order and existing broader rules. Keep administrative access restricted. Permit TCP 5432 only from the app VM's actual source address at the network firewall.

On the application VM, configure the five database variables in `/etc/examrush/app.env`. Set `DB_HOST` to the private DNS name, `DB_PORT` to the database port, `DB_NAME=examrush_test`, `DB_USER=examrush_user`, and `DB_PASSWORD` to the runtime password. Set `PGSSLMODE=verify-full` and `PGSSLROOTCERT` to the CA file readable by the app service. Install Gunicorn and the Nginx site using [the native app service instructions](README.md#install-the-app-services). The service waits for the network and connects to remote PostgreSQL.

## Split Docker Compose

On the database VM, create a private `docker/.env.db` using these keys:

```text
DB_BIND_ADDRESS=
DB_PORT=5432
DB_NAME=examrush_test
POSTGRES_PASSWORD=
POSTGRES_APP_PASSWORD=
DB_TLS_DIR=
```

`DB_TLS_DIR` must contain `server.crt`, `server.key`, and `pg_hba.conf`. Give the PostgreSQL user read access to the key with PostgreSQL-compatible ownership and permissions. Keep local administration and initialization available through the Unix socket. A minimal test HBA file starts with `local all postgres peer`, followed by the `hostssl` rule for the actual app source IP and database role. Avoid broader host rules. Verify inbound filtering before publishing the port. Docker port forwarding can bypass ordinary UFW rules, so use a network firewall or Docker-compatible filtering in addition to the HBA restriction. [Docker packet filtering](https://docs.docker.com/engine/network/packet-filtering-firewalls/#docker-and-ufw)

For Docker's iptables backend, scope the firewall rule to the original client-to-database direction. The database reply packets share the same original destination in conntrack. In the test below, `APP_VM_IP` is the authorized application VM address, `DB_BIND_ADDRESS` is the database VM address, and `DB_PORT` is its published port.

```bash
sudo iptables -I DOCKER-USER -p tcp ! -s "$APP_VM_IP" -m conntrack \
  --ctdir ORIGINAL --ctorigdst "$DB_BIND_ADDRESS" --ctorigdstport "$DB_PORT" -j DROP
```

```bash
docker compose --env-file docker/.env.db -f docker/compose.db.yaml config -q
docker compose --env-file docker/.env.db -f docker/compose.db.yaml up -d --wait
```

On the application VM, create a private `docker/.env.app` using these keys:

```text
DB_HOST=
DB_PORT=5432
DB_NAME=examrush_test
DB_PASSWORD=
DB_CA_FILE=
SECRET_KEY=
COOKIE_SECURE=true
APP_PORT=8080
```

Match `DB_PASSWORD` to the database runtime password and set `DB_CA_FILE` to the verifying CA file. Use the server certificate name in `DB_HOST`. Compose sets `DB_USER=examrush_user` and verifies the PostgreSQL server certificate. Keep one stable `SECRET_KEY` across app replicas.

```bash
docker compose --env-file docker/.env.app -f docker/compose.app.yaml config -q
docker compose --env-file docker/.env.app -f docker/compose.app.yaml up -d --build --wait
```

## Browser access and verification

For shared testing, give Khadija the HTTPS application origin once it is reachable. Keep `COOKIE_SECURE=true` there. For a local HTTP-only demo, use `COOKIE_SECURE=false` in the isolated test environment and forward the app VM's loopback port over SSH. For example, from Windows, replace `APP_VM_IP` with the reachable application VM address:

```bash
ssh -N -L 18080:127.0.0.1:8080 omar@APP_VM_IP
```

Open `http://127.0.0.1:18080/portal/login`. Use one origin for both browser pages and API calls. Then verify student and instructor login, exam creation and submission, the database session source and TLS, and that the test data survives a controlled application restart. Before any container recreation, confirm the volume identity and back up the database.

## Verification on the lab VM

On December 14, 2026, the two Compose files passed a smoke test as separate projects on a disposable Docker network on one Ubuntu VM. The integrated application connected as `examrush_user` with hostname verification enabled and PostgreSQL reported TLS 1.3. After recreating the database container, the app still reported 1,000 students, 5 exams, and 50 questions.

### Verification across two VMs

The December 14, 2026 run then used two separate Ubuntu 24.04 VMware guests on a private NAT network. The app host was `192.168.58.140` and the database host was `192.168.58.141`. The test combined the deployment branch at `c7c1a31` with the frontend integration branch at `f438d6b`. Both deployments used PostgreSQL 18.7, the restricted `examrush_user` role, and separate `examrush_test` databases. A temporary lab CA verified the database DNS name through `PGSSLMODE=verify-full`. The app host resolved that name through its hosts file for native mode and through a Compose `extra_hosts` override for the lab.

| Check | Native VM | Docker Compose |
| --- | --- | --- |
| App to database | Gunicorn and Nginx on the app VM connected to PostgreSQL on `192.168.58.141:5432` | Flask container on the app VM connected to PostgreSQL published at `192.168.58.141:55432` |
| Database session | `examrush_user` from `192.168.58.140`, TLS 1.3 | `examrush_user` from `192.168.58.140`, TLS 1.3 |
| App and persistence | Student and instructor login passed. Exam ID 6 was readable after restarting PostgreSQL. | Student and instructor login passed. Exam ID 6 was readable after recreating the container with the same named volume. |
| Access from Windows | Portal returned HTTP 200 over SSH forwarding. Direct TCP to the database timed out. | Portal returned HTTP 200 over SSH forwarding. Direct TCP to the database timed out. |

On the application VM, check the native portal with `curl -fsS http://127.0.0.1:8080/portal/login`. In Compose mode, use the configured app port, `18081` for this run. In the active application database connection, the following query identifies the role, actual source, and TLS version:

```sql
SELECT current_user, current_database(), host(inet_client_addr()) AS client_ip,
       ssl, version
FROM pg_stat_ssl
WHERE pid = pg_backend_pid();
```

Sign in with a synthetic instructor, create a draft exam, and record the exam ID. Run the restart for the relevant mode on the database VM and then reload the same exam in the instructor portal or through `GET /instructor/exams/{id}`:

```bash
sudo systemctl restart postgresql@18-main

sudo docker compose -p examrush-omar-db --env-file docker/.env.db -f docker/compose.db.yaml \
  up -d --force-recreate --wait
```

Windows forwarded ports `18080` and `18082` to the respective native and Compose app listeners. The HTTP listeners stayed on the app VM's loopback interface. The team's shared environment can use its own certificate, private addresses, and HTTPS application URL.
