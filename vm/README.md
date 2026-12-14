# Native Ubuntu VM deployment

For a remote database on a second VM, use [the Phase II guide](two-vm.md).

This setup runs PostgreSQL 18 as an Ubuntu service, Gunicorn behind Nginx, and the Flask app under a dedicated OS account. The sample Nginx site listens on `127.0.0.1:8080`. Gunicorn listens on `127.0.0.1:8000`. Run the steps on the native VM with sudo access. Use a dedicated VM or choose ports that are free on the host.

## Prepare PostgreSQL

Install PostgreSQL 18 from your approved Ubuntu package source. The other host packages are `python3-venv`, `nginx`, and `rsync`. Keep PostgreSQL bound to loopback for this setup.

For a **new database** with no existing `examrush_user` role, run from the repository root. The password is read without echo and must match `DB_PASSWORD` in the application environment.

```bash
(
  set -e
  sudo -u postgres createdb examrush_db
  read -rsp 'Application database password: ' POSTGRES_APP_PASSWORD
  printf '\n'
  export POSTGRES_APP_PASSWORD
  sudo --preserve-env=POSTGRES_APP_PASSWORD -u postgres \
    psql -X -v ON_ERROR_STOP=1 -d examrush_db < database/k8s-init/00-create-app-role.sql
  for file in database/schema.sql database/seed.sql database/k8s-init/zz-grant-app-role.sql; do
    sudo -u postgres psql -X -v ON_ERROR_STOP=1 -d examrush_db < "$file"
  done
)
```

Run the optional synthetic fixture as the database administrator on a dedicated test database:

```bash
sudo -u postgres psql -X -v ON_ERROR_STOP=1 -d examrush_db < database/test_seed.sql
```

For an existing database, back up and verify a restore first, then follow the [shared database upgrade guide](../docs/database_development.md). Existing data stays in its current PostgreSQL data directory. Apply the reviewed runtime grant file after checking the schema version and role.

## Install the app services

```bash
getent passwd examrush >/dev/null || sudo useradd --system --user-group --no-create-home --shell /usr/sbin/nologin examrush
sudo install -d -m 0755 /opt/examrush/app
sudo rsync -r app/ /opt/examrush/app/
sudo python3 -m venv /opt/examrush/.venv
sudo /opt/examrush/.venv/bin/pip install -r /opt/examrush/app/requirements.txt
sudo install -d -m 0750 /etc/examrush
if ! sudo test -e /etc/examrush/app.env; then
  sudo install -m 0600 vm/app.env.example /etc/examrush/app.env
fi
sudoedit /etc/examrush/app.env
```

Set `DB_PASSWORD` and a random `SECRET_KEY` in `/etc/examrush/app.env`. Keep `COOKIE_SECURE=true` for HTTPS or set it to `false` for a loopback HTTP demo.

```bash
sudo install -m 0644 vm/examrush.service /etc/systemd/system/examrush.service
sudo install -m 0644 vm/examrush.nginx.conf /etc/nginx/sites-available/examrush
sudo ln -s /etc/nginx/sites-available/examrush /etc/nginx/sites-enabled/examrush
sudo systemctl daemon-reload
sudo systemctl enable --now examrush.service
sudo nginx -t && sudo systemctl reload nginx
curl -fsS http://127.0.0.1:8080/
```

Use the reviewed authentication build and its matching grants, described in the [Compose guide](../docker/README.md), before testing login. For browser access from another machine, use an SSH tunnel for the loopback demo or configure an approved HTTPS endpoint.
