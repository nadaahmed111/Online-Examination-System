# ExamRush with Docker Compose

For separate application and database VMs, see [the two-VM deployment guide](../vm/two-vm.md). The steps on this page are for the single-host Compose stack.

Run the commands below from the repository root with Docker Engine and Docker Compose available. The app listens on `127.0.0.1:8080` by default. PostgreSQL is reachable inside the Compose network on `db:5432`.

## Start the stack

```bash
umask 077
cp docker/.env.example docker/.env
chmod 600 docker/.env
```

Set independent random values for `POSTGRES_PASSWORD`, `POSTGRES_APP_PASSWORD`, and `SECRET_KEY` in `docker/.env`. Keep that file outside Git. Set `COOKIE_SECURE=false` for a local HTTP-only authentication demo. Keep it `true` behind HTTPS.

```bash
docker compose --env-file docker/.env -f docker/compose.yaml up -d --build --wait
docker compose --env-file docker/.env -f docker/compose.yaml ps
curl -fsS http://127.0.0.1:8080/
```

Compose configures `DB_HOST=db`, `DB_PORT=5432`, `DB_NAME=examrush_db`, and `DB_USER=examrush_user`. It supplies `DB_PASSWORD` from the application password. PostgreSQL uses the separate `postgres` admin account for initialization. The runtime grants come from the same SQL file as Kubernetes.

The current image serves the prototype. Before deploying the authentication build, use the updated backend and the matching grants from [PR #12](https://github.com/nadaahmed111/ExamRush/pull/12) and [PR #13](https://github.com/nadaahmed111/ExamRush/pull/13). On a database that is already initialized, apply the grant SQL as the database administrator. Every app replica must use the same `SECRET_KEY`.

## Load optional test data

Fresh initialization uses the shared `database/schema.sql` and `database/seed.sql` and starts with zero synthetic rows. Load the same `test_seed.sql` used by the other deployment models in a dedicated test project. Use a different app port if another project is using port 8080.

```bash
docker compose --env-file docker/.env -f docker/compose.yaml exec -T db \
  psql -X -v ON_ERROR_STOP=1 -U postgres -d examrush_db \
  < database/test_seed.sql
curl -fsS http://127.0.0.1:8080/
```

The endpoint reports 1,000 students, 5 exams, and 50 questions after seeding a fresh database. Haneen's account provisioning script is separate from the fixture. Run it only in a test database and follow the [backend authentication guide](https://github.com/nadaahmed111/ExamRush/blob/feature/backend/docs/backend_authentication.md).

## Existing databases and persistence

The updated Compose stack uses the `examrush_pgdata_v2` named volume. The volume from the original Compose setup is kept separate because the original setup initialized PostgreSQL with `examrush_user` as its admin. A fresh v2 stack won't show records from that original volume.

If the old volume contains records you need, back up and restore them into a separate staging database first. Follow the [shared database upgrade guide](../docs/database_development.md) to apply migrations `001` and `002` only to a Phase I schema. Verify representative records and the replacement runtime role before switching over. Changing `POSTGRES_*` in Compose does not alter accounts or apply migrations on a populated volume.

To verify persistence on a test project, recreate the database container and compare the HTTP response. Use `docker compose down` to stop the stack and keep its volume.

```bash
docker compose --env-file docker/.env -f docker/compose.yaml up -d --force-recreate --wait db
curl -fsS http://127.0.0.1:8080/
docker compose --env-file docker/.env -f docker/compose.yaml down
```

## Verification on the Ubuntu VM

A separate Compose project used port 18082 and a new volume. Both services reached healthy status. The endpoint reported zero rows before seeding and 1,000 students, 5 exams, and 50 questions after seeding. PostgreSQL reported that the app role lacked superuser, schema creation, and student insert privileges. The database container ID changed during recreation and the named volume stayed the same. The endpoint returned the same counts afterward.

The images below are rendered from the VM's captured terminal output.

![Compose service health, app connectivity, and optional seed output](evidence/compose-connectivity.png)

![Compose database container replacement and persistence output](evidence/compose-persistence.png)
