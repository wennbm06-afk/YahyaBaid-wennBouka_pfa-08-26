"""Télécharge une fois le modèle de la recherche par le sens (RAG-9, 22/12/2026).

Lit configs/rag.yaml (recherche.sens : modele, revision, fichiers) et télécharge, à cette version exacte et
seulement ces fichiers, dans le cache local de Hugging Face (~/.cache/huggingface). Ensuite, l'application lit le
modèle hors ligne (hors_ligne: true) : aucun accès réseau au démarrage, aucune question envoyée au dehors.
Seul ce script accède au réseau, et seulement pour télécharger le modèle (aucune donnée envoyée).

Usage : python scripts/telecharger_modele_sens.py     (depuis backend/, avec PYTHONPATH=src)
"""
from __future__ import annotations

import sys
from pathlib import Path

from huggingface_hub import hf_hub_download

from pfa08.tutoring.corpus import lire_config


def main() -> int:
    sens = lire_config()["recherche"]["sens"]
    for fichier in sens["fichiers"]:
        chemin = Path(hf_hub_download(sens["modele"], fichier, revision=sens["revision"]))
        print(f"{fichier} : {chemin.stat().st_size / 1e6:.1f} Mo")
    print(f"modèle {sens['modele']} à la version {sens['revision'][:12]} disponible hors ligne")
    return 0


if __name__ == "__main__":
    sys.exit(main())
