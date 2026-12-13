"""Banque d'exercices du démonstrateur : lecture des fichiers listés dans configs/demonstrateur.yaml.

Rôle : source unique de la banque pour le service du tuteur (tuteur/service.py) et pour l'initialisation de
PostgreSQL (api/stockage.py), qui lisaient chacun echantillon_v0.yaml en dur. La banque est la réunion de
plusieurs fichiers (v0 : 6 exercices écrits en S2 ; v1 : complément du 13/12/2026 ; tous encore à relire), sans en modifier
aucun ; chaque exercice garde la version de son fichier (colonne version_banque de la table exercice).
Jalon : complétion de la banque d'exercices (journal du 13/12/2026).
"""
from __future__ import annotations

from typing import Any

import yaml

from pfa08.chemins import RACINE_BACKEND

# Configuration du démonstrateur, relative à backend/ ; sa clé banques_exercices liste les fichiers à lire.
FICHIER_DEMONSTRATEUR = "configs/demonstrateur.yaml"
# Clé ajoutée à chaque exercice chargé : version du fichier dont il vient (jamais publiée : liste blanche).
CLE_VERSION = "version_banque"


class BanqueIncoherente(ValueError):
    """Deux fichiers de la banque déclarent le même identifiant d'exercice."""


def charger_banque(fichiers: list[str]) -> list[dict[str, Any]]:
    """Lit et réunit les fichiers de banque, dans l'ordre donné.

    Paramètre : fichiers, chemins relatifs à backend/.
    Renvoie : les exercices de tous les fichiers, chacun complété de CLE_VERSION.
    Lève : BanqueIncoherente si un identifiant apparaît deux fois (un exercice ne doit avoir qu'une définition,
    sinon la correction dépendrait de l'ordre de lecture).
    """
    exercices: list[dict[str, Any]] = []
    vus: set[str] = set()
    for fichier in fichiers:
        contenu = yaml.safe_load((RACINE_BACKEND / fichier).read_text(encoding="utf-8"))
        for e in contenu["exercices"]:
            if e["id"] in vus:
                raise BanqueIncoherente(f"exercice {e['id']} défini deux fois (dernier fichier : {fichier})")
            vus.add(e["id"])
            exercices.append({**e, CLE_VERSION: str(contenu["version"])})
    return exercices


def fichiers_banque_demonstrateur() -> list[str]:
    """Fichiers de banque du démonstrateur (clé banques_exercices de configs/demonstrateur.yaml)."""
    configuration = yaml.safe_load((RACINE_BACKEND / FICHIER_DEMONSTRATEUR).read_text(encoding="utf-8"))
    return list(configuration["banques_exercices"])


def charger_banque_demonstrateur() -> list[dict[str, Any]]:
    """Banque complète du démonstrateur : charger_banque appliqué aux fichiers de la configuration."""
    return charger_banque(fichiers_banque_demonstrateur())
