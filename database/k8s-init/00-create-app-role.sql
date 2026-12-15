\getenv app_password POSTGRES_APP_PASSWORD

CREATE ROLE examrush_user
  WITH LOGIN
  PASSWORD :'app_password';

SELECT format('GRANT CONNECT ON DATABASE %I TO examrush_user', current_database())
\gexec
GRANT USAGE ON SCHEMA public TO examrush_user;
