"""Empreintes SHA-256 des artefacts de preuve (manifestes, configurations, prédictions, résultats).

Deux exécutions de la chaîne sur des machines différentes doivent produire les mêmes empreintes pour
les manifestes et les fichiers de données ; les fichiers de résultats peuvent différer au-delà de la
4e décimale selon les versions de bibliothèques (voir docs/rejeu.md).
Usage : python backend/scripts/empreintes.py     Sortie : reports/rejeu/empreintes.csv
"""
import hashlib
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_PROJET  # noqa: E402
MOTIFS = ["data/raw/*.csv", "data/processed/*.csv", "data/splits/*", "backend/configs/*.yaml", "backend/domain_model/*.yaml",
          "reports/bkt/predictions_test.csv", "reports/dkt/predictions_test_dkt*.csv",
          "reports/resultats_s3.json", "reports/resultats_s4.json", "reports/s4/*", "reports/audit/*.json",
          "reports/dkt/graines.csv", "reports/s5/*.json", "reports/s5/*.csv", "docs/grille_relecture_*.csv"]
lignes = []
for motif in MOTIFS:
    for f in sorted(RACINE_PROJET.glob(motif)):
        if f.is_file():
            h = hashlib.sha256(f.read_bytes()).hexdigest()
            lignes.append({"fichier": str(f.relative_to(RACINE_PROJET)), "octets": f.stat().st_size, "sha256": h})
out = RACINE_PROJET / "reports/rejeu/empreintes.csv"
out.parent.mkdir(parents=True, exist_ok=True)
pd.DataFrame(lignes).to_csv(out, index=False)
print(pd.DataFrame(lignes).to_string(index=False))
