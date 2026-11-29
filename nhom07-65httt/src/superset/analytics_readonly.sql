SELECT format(
    'CREATE ROLE analytics_ro LOGIN PASSWORD %L NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION',
    :'analytics_ro_password'
)
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'analytics_ro')
\gexec

ALTER ROLE analytics_ro
    LOGIN PASSWORD :'analytics_ro_password'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION
    NOBYPASSRLS CONNECTION LIMIT 5;
ALTER ROLE analytics_ro SET default_transaction_read_only = on;
ALTER ROLE analytics_ro SET search_path = analytics;

GRANT CONNECT ON DATABASE :"database_name" TO analytics_ro;
GRANT USAGE ON SCHEMA analytics TO analytics_ro;
REVOKE INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER
    ON ALL TABLES IN SCHEMA analytics FROM analytics_ro;
REVOKE ALL ON ALL TABLES IN SCHEMA analytics FROM analytics_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA analytics TO analytics_ro;
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM analytics_ro;
ALTER DEFAULT PRIVILEGES FOR ROLE :"db_owner" IN SCHEMA analytics
    GRANT SELECT ON TABLES TO analytics_ro;
