#!/usr/bin/env bash
# Dossier de rejeu — exécute toute la chaîne S2 -> S4 dans un environnement Python NEUF.
# Usage : bash scripts/rejeu.sh [dossier_venv]      (≈ 35 min sur 2 cœurs CPU, plus l installation)
# Chaque étape écrit son journal dans reports/rejeu/ ; le script s'arrête à la première erreur.
set -euo pipefail
cd "$(dirname "$0")/.."
VENV="${1:-/tmp/venv_rejeu_pfa08}"
LOG=reports/rejeu
mkdir -p "$LOG"

rm -rf "$VENV"
python3 -m venv "$VENV"
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q -r requirements.txt
PY="$VENV/bin/python"
{ echo "date_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"; "$PY" --version; uname -srm; "$VENV/bin/pip" freeze; } > "$LOG/environnement.txt"

etape () { echo ">>> $1"; shift; "$@" > "$LOG/$NOM.txt" 2>&1; echo "    ok ($LOG/$NOM.txt)"; }
NOM=01_pytest            etape "tests unitaires"            "$PY" -m pytest -q
NOM=02_check_graph       etape "graphe de prérequis"        "$PY" scripts/check_graph.py
NOM=03_audit_split       etape "audit et partition"         "$PY" scripts/run_audit_and_split.py
NOM=04_kt_s3             etape "K0a, K0b, BKT (S3)"         "$PY" scripts/run_kt_experiments.py
NOM=05_dkt               etape "DKT (S4)"                   "$PY" -u scripts/run_dkt.py
NOM=06_evaluation_s4     etape "évaluation S4"              "$PY" scripts/evaluate_s4.py
NOM=07_dkt_mono          etape "DKT sensibilité (b)"        "$PY" -u scripts/run_dkt.py --sous-ensemble mono
NOM=08_sensibilite_mono  etape "sensibilité (b)"            "$PY" scripts/run_sensibilite_mono.py
NOM=09_empreintes        etape "empreintes des artefacts"   "$PY" scripts/empreintes.py
echo "Rejeu terminé. Comparer reports/rejeu/empreintes.csv avec la version jointe au rapport."
