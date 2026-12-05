
#!/usr/bin/env bash

# ExamRush Hybrid Deployment
# Native PostgreSQL database setup
# Run on the dedicated Ubuntu Database VM.

set -euo pipefail

DB_NAME="examrush_db"
DB_USER="examrush_user"
DB_HOST="${DB_HOST:-192.168.17.137}"
APP_HOST="${APP_HOST:-192.168.17.128}"
PG_VERSION="18"
PG_CONF="/etc/postgresql/${PG_VERSION}/main"

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "[1/7] Installing PostgreSQL..."

sudo apt update
sudo apt install -y postgresql-18 postgresql-client-18 ufw

sudo systemctl enable --now postgresql

echo "[2/7] Creating database user..."

if ! sudo -u postgres psql -tAc \
    "SELECT 1 FROM pg_roles WHERE rolname='${DB_USER}'" | grep -qx 1; then

    sudo -u postgres createuser --login "$DB_USER"
fi

echo "Set the database user password:"

sudo -u postgres psql -c "\\password ${DB_USER}"

echo "[3/7] Creating database..."

if ! sudo -u postgres psql -tAc \
    "SELECT 1 FROM pg_database WHERE datname='${DB_NAME}'" | grep -qx 1; then

    sudo -u postgres createdb --owner="$DB_USER" "$DB_NAME"
fi

echo "[4/7] Configuring PostgreSQL networking..."

sudo sed -i -E \
    "s/^#?[[:space:]]*listen_addresses[[:space:]]*=.*/listen_addresses = 'localhost,${DB_HOST}'/" \
    "${PG_CONF}/postgresql.conf"

HBA_RULE="hostssl ${DB_NAME} ${DB_USER} ${APP_HOST}/32 scram-sha-256"

if ! sudo grep -Fxq "$HBA_RULE" "${PG_CONF}/pg_hba.conf"; then
    printf '\n# ExamRush Hybrid Deployment\n%s\n' "$HBA_RULE" \
        | sudo tee -a "${PG_CONF}/pg_hba.conf" > /dev/null
fi

sudo systemctl restart postgresql

echo "[5/7] Initializing database schema and seed data..."

psql -h localhost -U "$DB_USER" -d "$DB_NAME" \
    -W -v ON_ERROR_STOP=1 \
    -f "${PROJECT_DIR}/database/schema.sql"

psql -h localhost -U "$DB_USER" -d "$DB_NAME" \
    -W -v ON_ERROR_STOP=1 \
    -f "${PROJECT_DIR}/database/seed.sql"

echo "[6/7] Configuring firewall..."

sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from "$APP_HOST" to any port 5432 proto tcp

echo "Review firewall rules before enabling UFW."
sudo ufw show added

echo "[7/7] Verifying PostgreSQL..."

pg_lsclusters
sudo ss -lntp | grep 5432

echo "Verifying database contents..."

psql -h localhost -U "$DB_USER" -d "$DB_NAME" -W \
    -v ON_ERROR_STOP=1 \
    -c "SELECT COUNT(*) AS students FROM students;" \
    -c "SELECT COUNT(*) AS exams FROM exams;" \
    -c "SELECT COUNT(*) AS questions FROM questions;"

echo "ExamRush database setup completed."
echo "Database host: ${DB_HOST}"
echo "Database name: ${DB_NAME}"
echo "Authorized client: ${APP_HOST}"
echo "Database port: 5432"
