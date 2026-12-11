#!/usr/bin/env bash
# Dossier de rejeu — exécute toute la chaîne S2 -> S4 dans un environnement Python NEUF.
# Usage (depuis la racine du dépôt) : [COMPLET=1] bash backend/scripts/rejeu.sh [dossier_venv]      (≈ 35 min sur 2 cœurs CPU, plus l installation)
# Chaque étape écrit son journal dans reports/rejeu/ ; le script s'arrête à la première erreur.
# Depuis le 11/12/2026, le Python est sous backend/ ; reports/ et data/ restent à la racine du dépôt.
set -euo pipefail
cd "$(dirname "$0")/../.."          # racine du dépôt (ce script est dans backend/scripts/)
VENV="${1:-/tmp/venv_rejeu_pfa08}"
LOG=reports/rejeu
mkdir -p "$LOG"

rm -rf "$VENV"
python3 -m venv "$VENV"
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q -r backend/requirements.txt
PY="$VENV/bin/python"
{ echo "date_utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"; "$PY" --version; uname -srm; "$VENV/bin/pip" freeze; } > "$LOG/environnement.txt"

etape () { echo ">>> $1"; shift; "$@" > "$LOG/$NOM.txt" 2>&1; echo "    ok ($LOG/$NOM.txt)"; }
NOM=01_pytest            etape "tests unitaires"            "$PY" -m pytest -q -c backend/pytest.ini --rootdir backend
NOM=02_check_graph       etape "graphe de prérequis"        "$PY" backend/scripts/check_graph.py
NOM=03_audit_split       etape "audit et partition"         "$PY" backend/scripts/run_audit_and_split.py
NOM=04_kt_s3             etape "K0a, K0b, BKT (S3)"         "$PY" backend/scripts/run_kt_experiments.py
NOM=05_dkt               etape "DKT (S4)"                   "$PY" -u backend/scripts/run_dkt.py
NOM=06_evaluation_s4     etape "évaluation S4"              "$PY" backend/scripts/evaluate_s4.py
NOM=07_dkt_mono          etape "DKT sensibilité (b)"        "$PY" -u backend/scripts/run_dkt.py --sous-ensemble mono
NOM=08_sensibilite_mono  etape "sensibilité (b)"            "$PY" backend/scripts/run_sensibilite_mono.py
NOM=10_recommandation    etape "scénarios R0-R2 (S5)"       "$PY" backend/scripts/run_recommandation.py
NOM=11_simulation        etape "simulation 150 pas (S5)"    "$PY" backend/scripts/run_simulation.py 150
NOM=12_simulation_400    etape "simulation 400 pas (S5)"    "$PY" backend/scripts/run_simulation.py 400
NOM=13_audit_ordre       etape "audit de l'ordre (S5)"      "$PY" backend/scripts/audit_ordre_fenetres.py ordre
NOM=14_fenetres          etape "fenêtres, modèle 200 (S5)"  "$PY" backend/scripts/audit_ordre_fenetres.py evaluation
NOM=15_secondaires       etape "métriques secondaires (S5)" "$PY" backend/scripts/metriques_secondaires.py
NOM=16_postgres          etape "persistance PostgreSQL"     bash backend/scripts/pg_local.sh "$PY"
if [ "${COMPLET:-0}" = "1" ]; then   # réentraînements longs (≈ 25 min) : 5 graines DKT, fenêtres 100 et 400
  rm -rf reports/dkt/graines
  NOM=17_graines         etape "DKT 5 graines (clôture S4)" "$PY" -u backend/scripts/run_dkt_graines.py
  NOM=18_fenetre_100     etape "DKT fenêtre 100 (S5)"       "$PY" -u backend/scripts/audit_ordre_fenetres.py entrainer 100
  NOM=19_fenetre_400     etape "DKT fenêtre 400 (S5)"       "$PY" -u backend/scripts/audit_ordre_fenetres.py entrainer 400
fi
NOM=20_fenetres_resume   etape "résumé fenêtres (S5)"       "$PY" backend/scripts/audit_ordre_fenetres.py resume
NOM=09_empreintes        etape "empreintes des artefacts"   "$PY" backend/scripts/empreintes.py
echo "Rejeu terminé. Comparer reports/rejeu/empreintes.csv avec la version jointe au rapport."
