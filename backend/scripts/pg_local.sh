#!/usr/bin/env bash
# Démarre un serveur PostgreSQL temporaire, exécute les tests de persistance, puis l'arrête et l'efface.
# Usage (depuis la racine du dépôt) : bash backend/scripts/pg_local.sh [python] [> journal.txt]
# Nécessite les binaires PostgreSQL (initdb, pg_ctl, psql) : dans le PATH, sous /usr/lib/postgresql/*/bin
# (Linux) ou sous "C:/Program Files/PostgreSQL/*/bin" (Windows, Git Bash).
# La sortie commence par un en-tête (date, révision, versions, commandes) : redirigée vers un fichier, elle
# forme le journal du passage (S8, étape A3 : reports/rejeu/s8_a3_postgresql/).
# Correction du 16/12/2026 : chemins entre guillemets (le chemin Windows contient une espace) ; sous Windows,
# connexion TCP sur localhost, le serveur n'y ouvrant pas de socket Unix dans un dossier choisi.
# UI-1 (22/12/2026) : tests/test_comptes_postgres.py ajouté (comptes et sessions dans PostgreSQL).
# CORR-1 (22/12/2026) : tests/test_corrections_postgres.py ajouté (corrections vues dans PostgreSQL).
set -euo pipefail
cd "$(dirname "$0")/.."          # backend/ : pytest.ini et tests/ y sont
PY="${1:-python3}"
PORT=55432

PG_CTL="$(command -v pg_ctl 2>/dev/null || true)"
if [ -z "$PG_CTL" ]; then        # dernier emplacement trouvé (version la plus récente par ordre alphabétique)
  for candidat in /usr/lib/postgresql/*/bin/pg_ctl "/c/Program Files/PostgreSQL/"*/bin/pg_ctl.exe; do
    [ -e "$candidat" ] && PG_CTL="$candidat"
  done
fi
[ -n "$PG_CTL" ] || { echo "pg_ctl introuvable : installer PostgreSQL ou l'ajouter au PATH" >&2; exit 1; }
BIN="$(dirname "$PG_CTL")"
DIR="$(mktemp -d)"

case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*)          # Windows : chemins Windows pour les binaires natifs, connexion TCP
    DATA="$(cygpath -w "$DIR")\\data"; JOURNAL_SERVEUR="$(cygpath -w "$DIR")\\serveur.log"
    OPTIONS="-p $PORT -c listen_addresses=localhost"
    DSN="postgresql://postgres@localhost:$PORT/postgres"
    RUN=(bash -c) ;;
  *)                             # Linux : socket Unix dans le dossier temporaire, aucun port réseau ouvert
    DATA="$DIR/data"; JOURNAL_SERVEUR="$DIR/serveur.log"
    OPTIONS="-k $DIR -p $PORT -c listen_addresses="
    DSN="postgresql://postgres@localhost:$PORT/postgres?host=$DIR"
    if [ "$(id -u)" = "0" ]; then          # initdb refuse root : on passe par l'utilisateur postgres
      id -u postgres >/dev/null 2>&1 || useradd -m postgres
      chown postgres "$DIR"; RUN=(su postgres -c)
    else
      RUN=(bash -c)
    fi ;;
esac

"${RUN[@]}" "\"$BIN/initdb\" -D \"$DATA\" -A trust -U postgres -E UTF8 --no-locale >/dev/null && \"$BIN/pg_ctl\" -D \"$DATA\" -o \"$OPTIONS\" -l \"$JOURNAL_SERVEUR\" -w start >/dev/null"
trap '"${RUN[@]}" "\"$BIN/pg_ctl\" -D \"$DATA\" -w stop >/dev/null"; rm -rf "$DIR"' EXIT

echo "# Tests PostgreSQL — serveur temporaire (backend/scripts/pg_local.sh)"
echo "date (UTC) : $(date -u '+%Y-%m-%d %H:%M:%S')"
echo "révision : $(git rev-parse HEAD 2>/dev/null || echo inconnue) ; fichiers modifiés non commités : $(git status --porcelain 2>/dev/null | grep -vc '^??' || true)"
echo "système : $(uname -srm)"
echo "python : $("$PY" -c 'import sys; print(sys.version)')"
echo "psycopg : $("$PY" -c 'import psycopg; print(psycopg.__version__)')"
echo "serveur : $("$BIN/psql" "$DSN" -Atc 'select version()')"
echo "commande : PFA08_TEST_DSN=$DSN $PY -m pytest -v -rs tests/test_persistance.py tests/test_persistance_s8.py tests/test_persistance_b2.py tests/test_persistance_b3.py tests/test_persistance_b4.py tests/test_comptes_postgres.py tests/test_corrections_postgres.py tests/test_historique_postgres.py tests/test_sessions_postgres.py"
echo
set +e
PFA08_TEST_DSN="$DSN" "$PY" -m pytest -v -rs tests/test_persistance.py tests/test_persistance_s8.py tests/test_persistance_b2.py tests/test_persistance_b3.py tests/test_persistance_b4.py tests/test_comptes_postgres.py tests/test_corrections_postgres.py tests/test_historique_postgres.py tests/test_sessions_postgres.py
CODE=$?
set -e
echo "code de sortie de pytest : $CODE"
exit $CODE
