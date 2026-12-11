#!/usr/bin/env bash
# Démarre un serveur PostgreSQL temporaire, exécute les tests de persistance, puis l'arrête.
# Usage (depuis la racine du dépôt) : bash backend/scripts/pg_local.sh [python]     (nécessite les binaires PostgreSQL : initdb, pg_ctl)
set -euo pipefail
cd "$(dirname "$0")/.."          # backend/ : pytest.ini et tests/ y sont
PY="${1:-python3}"
BIN="$(dirname "$(command -v pg_ctl 2>/dev/null || ls -d /usr/lib/postgresql/*/bin/pg_ctl | tail -1)")"
DIR="$(mktemp -d)"; PORT=55432
if [ "$(id -u)" = "0" ]; then          # initdb refuse root : on passe par l'utilisateur postgres
  id -u postgres >/dev/null 2>&1 || useradd -m postgres
  chown postgres "$DIR"; RUN="su postgres -c"
else
  RUN="bash -c"
fi
$RUN "$BIN/initdb -D $DIR/data -A trust -U postgres >/dev/null && $BIN/pg_ctl -D $DIR/data -o '-k $DIR -p $PORT' -l $DIR/log -w start >/dev/null"
trap '$RUN "$BIN/pg_ctl -D $DIR/data -w stop >/dev/null"; rm -rf "$DIR"' EXIT
PFA08_TEST_DSN="postgresql://postgres@localhost:$PORT/postgres?host=$DIR" "$PY" -m pytest -q tests/test_persistance.py
