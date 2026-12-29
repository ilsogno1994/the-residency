#!/bin/bash
# throwaway local Postgres; never touches a real project
set -u; cd "$(dirname "$0")"; PG=/usr/lib/postgresql/16/bin; W=$(mktemp -d); cp stubs.sql test.sql ../schema.sql $W; chown -R postgres $W; cd $W
su postgres -c "$PG/initdb -D $W/d >/dev/null && $PG/pg_ctl -D $W/d -o '-p 5499 -k $W -c listen_addresses=' -l $W/log -w start >/dev/null
for f in stubs schema test; do psql -h $W -p 5499 -v ON_ERROR_STOP=1 -q -f \$f.sql 2>&1 | grep -E 'ok |ERROR|FAIL|LINE|DETAIL'; done; $PG/pg_ctl -D $W/d -m immediate stop >/dev/null"
rm -rf "$W"
