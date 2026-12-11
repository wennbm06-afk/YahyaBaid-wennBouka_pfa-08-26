"""Racines du dépôt : la seule source des chemins de fichiers du backend.

Rôle : depuis la séparation backend / frontend (journal du 11/12/2026), le dépôt a deux racines.
  * RACINE_BACKEND (backend/) : ce que le code lit pour fonctionner : configs/, domain_model/ (YAML), sql/.
  * RACINE_PROJET (racine du dépôt) : ce que les rapports citent : reports/, data/, docs/, notebooks/.
Avant ce découpage, une racine unique servait aux deux usages ; chaque script la recalculait avec
Path(__file__).parents[n]. La centraliser ici évite qu'un déplacement de fichier casse un chemin en silence.

Ce module n'importe rien du projet : n'importe quel module, script ou test peut l'utiliser sans créer de
dépendance circulaire (knowledge_tracing/ n'importe toujours pas api/).
"""
from __future__ import annotations

from pathlib import Path

# Ce fichier est backend/src/pfa08/chemins.py : parents[0] = pfa08/, parents[1] = src/, parents[2] = backend/.
RACINE_BACKEND: Path = Path(__file__).resolve().parents[2]
RACINE_PROJET: Path = RACINE_BACKEND.parent
