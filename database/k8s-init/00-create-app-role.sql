\getenv app_password POSTGRES_APP_PASSWORD

CREATE ROLE examrush_user
  WITH LOGIN
  PASSWORD :'app_password';

GRANT CONNECT ON DATABASE examrush_db TO examrush_user;
GRANT USAGE ON SCHEMA public TO examrush_user;
