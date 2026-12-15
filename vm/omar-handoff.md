# Omar's two-VM handoff

Use two Ubuntu 26.04.1 LTS VMs on the same private VMware network. Give each VM a stable private address. The app VM runs either Gunicorn with Nginx or the app Compose project. The database VM runs either native PostgreSQL 18 or the database Compose project. Test one deployment mode at a time when using the same ports.

## Get the deployment branch

On both VMs, from an existing ExamRush checkout:

```bash
git status --short
git fetch origin
git switch feature/vm-docker-integration
git pull --ff-only origin feature/vm-docker-integration
```

For a new checkout, use `git clone --branch feature/vm-docker-integration https://github.com/nadaahmed111/Online-Examination-System.git ExamRush`. Authenticate using your own GitHub account. If the fast-forward pull reports divergence, preserve your local changes and use a fresh clone for deployment.

To reproduce the documented integration test build, run these commands on each VM from the updated deployment branch. This creates a local test branch and adds the frontend integration revision used in the earlier test.

```bash
git switch -c omar-local-integration-test
git merge --no-edit f438d6b
```

## Configure and test

1. On the DB VM, install PostgreSQL 18 for native mode or Docker Engine and Compose for container mode. Follow the [two-VM deployment guide](two-vm.md) to configure the test database, TLS, and access from the app VM's private address. For native PostgreSQL, install any custom configuration drop-in as `root:postgres` with mode `0640` so the PostgreSQL service can read it.
2. On the app VM, install `nginx` and `python3-venv` for native mode or Docker Engine, Compose and Buildx for container mode. Set `DB_HOST` to the private DNS name in the PostgreSQL certificate and set the database port for the selected mode. Install the database CA on the app VM. Use the [native service instructions](README.md#install-the-app-services) or the split Compose commands in the [two-VM guide](two-vm.md).
3. For Compose, copy [the app environment template](../docker/.env.app.example) to `docker/.env.app` on the app VM and [the DB environment template](../docker/.env.db.example) to `docker/.env.db` on the DB VM. Use separate admin and runtime database passwords. The app's `DB_PASSWORD` must match the DB project's `POSTGRES_APP_PASSWORD`. Keep these files private and generate your own TLS keys and session secret.
4. Verify the app connects to remote PostgreSQL, then verify the same test record after a native service restart or a Compose container recreation. Follow the [verification steps](two-vm.md#browser-access-and-verification). For a local Windows demo, forward the app VM's loopback port over SSH.

The two-VM results in the guide were recorded on Ubuntu 24.04. The Ubuntu 26.04.1 guests booted locally, and backups were taken of both databases. The full restore and deployment retest on 26.04.1 is still pending.
