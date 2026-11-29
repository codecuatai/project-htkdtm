#!/bin/sh
set -eu

until [ "$(psql -X -tA -c "SELECT to_regnamespace('analytics') IS NOT NULL")" = "t" ]; do
    echo "Waiting for analytics schema migration..."
    sleep 5
done

psql -X -v ON_ERROR_STOP=1 \
    -v "analytics_ro_password=$ANALYTICS_RO_PASSWORD" \
    -v "database_name=$POSTGRES_DB" \
    -v "db_owner=$POSTGRES_USER" \
    -f /scripts/analytics_readonly.sql
