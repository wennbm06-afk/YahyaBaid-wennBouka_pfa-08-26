#!/usr/bin/env python3
"""Lance toute la chaîne de constitution du corpus, dans l'ordre."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STEPS = [
    ["scripts/collect.py"],                          # notices constructeur (PDF)
    ["scripts/fetch_obd.py"],                        # codes OBD-II (CC0) -> fiches .md
    ["scripts/fetch_commons_icons.py", "--limit", "80"],  # pictogrammes -> planche .md
    ["scripts/fetch_commons_photos.py", "--per-query", "8"],  # photos libres de tableaux de bord
    ["scripts/build_docs.py"],                       # .md -> PDF + manifeste
    ["scripts/validate_corpus.py"],                  # contrôle qualité
]
for step in STEPS:
    print(f"\n===== {' '.join(step)} =====")
    rc = subprocess.call([sys.executable, *step], cwd=ROOT)
    if rc != 0:
        print(f"Étape en erreur (code {rc}) : corrigez puis relancez (les étapes sont reprenables).")
