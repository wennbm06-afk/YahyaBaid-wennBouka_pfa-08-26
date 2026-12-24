#!/usr/bin/env bash
# Démarre le démonstrateur en une commande (DEMARRER-1, 23/12/2026) : base PostgreSQL (si demandé), API FastAPI
# et serveur Vite du frontend ; Ctrl+C arrête ce que le script a lui-même lancé, et seulement cela.
# Usage (depuis la racine du dépôt) : bash backend/scripts/demarrer_demo.sh
#
# Aucun mot de passe dans le dépôt : la chaîne de connexion vient de la variable PFA08_DSN, sinon du fichier
# PFA08_DSN_FICHIER (par défaut ~/.pfa08/dsn, hors du dépôt, une ligne « postgresql://rôle:mot_de_passe@hôte:port/base »).
# Sans l'un ni l'autre, l'API démarre sur le stockage en mémoire (rien n'est gardé à l'arrêt).
# Variables facultatives :
#   PFA08_PYTHON   interpréteur Python où le backend est installé (défaut : python)
#   PFA08_PG_DATA  dossier de données d'un cluster PostgreSQL local à démarrer s'il ne répond pas
#   PFA08_PG_PORT  port de ce cluster (défaut : 5433) ; PFA08_PG_JOURNAL : son journal (défaut : $PFA08_PG_DATA/../trace.log)
#   PFA08_PORT_API port de l'API (défaut : 8000) ; le frontend garde son propre réglage (vite.config.ts).
#   PFA08_HOTE_API adresse d'écoute de l'API (défaut : 127.0.0.1, ce poste seul). 0.0.0.0 la rend joignable depuis
#                  le Wi-Fi, pour l'application mobile (MOBILE-1, 24/12/2026) : à réserver à un réseau de confiance,
#                  car le mot de passe et le jeton y circulent en clair (HTTP).
set -euo pipefail
RACINE="$(cd "$(dirname "$0")/../.." && pwd)"
PY="${PFA08_PYTHON:-python}"
PORT_API="${PFA08_PORT_API:-8000}"
HOTE_API="${PFA08_HOTE_API:-127.0.0.1}"
PORT_PG="${PFA08_PG_PORT:-5433}"
FICHIER_DSN="${PFA08_DSN_FICHIER:-$HOME/.pfa08/dsn}"

# Chaîne de connexion : variable, sinon fichier hors du dépôt ; jamais affichée (elle contient le mot de passe).
if [ -z "${PFA08_DSN:-}" ] && [ -f "$FICHIER_DSN" ]; then
  PFA08_DSN="$(head -n 1 "$FICHIER_DSN" | tr -d '\r')"
fi
if [ -n "${PFA08_DSN:-}" ]; then export PFA08_DSN; echo "Stockage : PostgreSQL (chaîne lue, non affichée)"
else echo "Stockage : en mémoire (ni PFA08_DSN ni $FICHIER_DSN)"; fi

# Binaires PostgreSQL : PATH, sinon emplacements usuels (même recherche que pg_local.sh).
trouver_pg() {
  local outil="$1" chemin
  chemin="$(command -v "$outil" 2>/dev/null || true)"
  if [ -z "$chemin" ]; then
    for candidat in /usr/lib/postgresql/*/bin/"$outil" "/c/Program Files/PostgreSQL/"*/bin/"$outil".exe; do
      [ -e "$candidat" ] && chemin="$candidat"
    done
  fi
  echo "$chemin"
}

PG_LANCE=""                      # dossier du cluster démarré par ce script (à arrêter en sortant)
PIDS=()
# Arrête un processus lancé par le script et toute sa descendance (npm lance node, qui lance Vite) : sous Windows
# (Git Bash), un « kill » n'atteint pas les programmes natifs enfants, d'où taskkill /T ; ailleurs, descente pgrep -P.
tuer_arbre() {
  local pid="$1" enfant
  if [ -r "/proc/$pid/winpid" ] && command -v taskkill >/dev/null 2>&1; then
    taskkill //T //F //PID "$(cat "/proc/$pid/winpid")" >/dev/null 2>&1 || true
  else
    for enfant in $(pgrep -P "$pid" 2>/dev/null); do tuer_arbre "$enfant"; done
    kill -TERM "$pid" 2>/dev/null || true
  fi
}
arreter() {
  echo; echo "Arrêt de ce que le script a lancé…"
  for pid in "${PIDS[@]}"; do tuer_arbre "$pid"; done
  wait 2>/dev/null || true
  if [ -n "$PG_LANCE" ]; then "$(trouver_pg pg_ctl)" -D "$PG_LANCE" -m fast stop >/dev/null 2>&1 || true; fi
}
trap arreter EXIT
trap 'exit 130' INT TERM

if [ -n "${PFA08_PG_DATA:-}" ]; then
  PG_ISREADY="$(trouver_pg pg_isready)"; PG_CTL="$(trouver_pg pg_ctl)"
  [ -n "$PG_CTL" ] || { echo "pg_ctl introuvable : installer PostgreSQL ou l'ajouter au PATH" >&2; exit 1; }
  if "$PG_ISREADY" -h localhost -p "$PORT_PG" -q; then
    echo "PostgreSQL répond déjà sur le port $PORT_PG : laissé tel quel."
  else
    JOURNAL_PG="${PFA08_PG_JOURNAL:-$(dirname "$PFA08_PG_DATA")/trace.log}"
    # Sortie redirigée vers un fichier : pg_ctl garde sinon le tube ouvert et la commande ne rend pas la main.
    "$PG_CTL" -D "$PFA08_PG_DATA" -l "$JOURNAL_PG" -o "-p $PORT_PG -c listen_addresses=localhost" -w start >/dev/null 2>&1 \
      || { echo "PostgreSQL n'a pas démarré : voir $JOURNAL_PG" >&2; exit 1; }
    PG_LANCE="$PFA08_PG_DATA"; echo "PostgreSQL démarré sur le port $PORT_PG (journal : $JOURNAL_PG)"
  fi
fi

# API : migrations appliquées au démarrage (stockage.initialiser()).
"$PY" -X utf8 -m uvicorn --app-dir "$RACINE/backend/src" pfa08.api.app:app --host "$HOTE_API" --port "$PORT_API" &
PIDS+=("$!")
# Frontend : serveur Vite (dépendances installées par « npm install » dans frontend/). Lancé par node, sans npm
# entre les deux : le PID gardé est celui du serveur lui-même, que l'arrêt atteint aussi sous Windows.
cd "$RACINE/frontend"
node node_modules/vite/bin/vite.js &
PIDS+=("$!")
cd "$RACINE"

if [ "$HOTE_API" != "127.0.0.1" ]; then echo "API ouverte sur le réseau ($HOTE_API) : réseau de confiance seulement (HTTP en clair)."; fi
echo "API : http://localhost:$PORT_API · frontend : voir l'adresse donnée par Vite ci-dessous · Ctrl+C pour tout arrêter."
wait -n "${PIDS[@]}"             # le premier qui s'arrête fait tout arrêter ; son code de sortie est rendu
