"""Variantes des exercices (VAR-1, 22/12/2026) : même question, autres noms et autres valeurs.

Rôle : lire le fichier de variantes (clé variantes_exercices de configs/demonstrateur.yaml) et compléter chaque
variante avec les champs de son exercice d'origine (compétence, prérequis mobilisés, difficulté, type, aides,
statut). Une variante n'entre PAS dans la banque que lit la recommandation : elle ne sert qu'après une correction
vue (corrections/service.py), pour valider la notion sans pouvoir recopier la correction.
"""
from __future__ import annotations

from typing import Any

import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.tuteur.banque import CLE_VERSION, FICHIER_DEMONSTRATEUR

# Champs repris de l'exercice d'origine ; la variante ne fournit que id, origine, enonce, solution et tests.
CHAMPS_HERITES = ("competence", "prerequis_mobilises", "difficulte", "type", "aides", "statut")


class VariantesIncoherentes(ValueError):
    """Variante dont l'origine n'existe pas, ou dont l'identifiant est déjà pris."""


def charger_variantes(banque: dict[str, dict[str, Any]], fichier: str) -> dict[str, dict[str, Any]]:
    """Variantes complétées, par identifiant, dans l'ordre du fichier.

    Lève : VariantesIncoherentes si une origine est inconnue ou si un identifiant est en double (avec la banque
    ou entre variantes).
    """
    contenu = yaml.safe_load((RACINE_BACKEND / fichier).read_text(encoding="utf-8"))
    variantes: dict[str, dict[str, Any]] = {}
    for v in contenu["variantes"]:
        origine = banque.get(v["origine"])
        if origine is None:
            raise VariantesIncoherentes(f"{v['id']} : exercice d'origine inconnu {v['origine']}")
        if v["id"] in banque or v["id"] in variantes:
            raise VariantesIncoherentes(f"identifiant déjà utilisé : {v['id']}")
        variantes[v["id"]] = {**{c: origine[c] for c in CHAMPS_HERITES}, **v, CLE_VERSION: str(contenu["version"])}
    return variantes


def charger_variantes_demonstrateur(banque: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Variantes du démonstrateur (fichier désigné par configs/demonstrateur.yaml)."""
    configuration = yaml.safe_load((RACINE_BACKEND / FICHIER_DEMONSTRATEUR).read_text(encoding="utf-8"))
    return charger_variantes(banque, configuration["variantes_exercices"])
