"""Normalisation du texte pour la recherche lexicale (RAG-3) : une seule fonction, partagée par l'index et la question.

Étapes, toutes réglées par configs/rag.yaml (section normalisation) : minuscules ; accents retirés (décomposition
Unicode NFKD) ; découpage sur tout caractère qui n'est ni lettre ni chiffre ; mots vides et mots trop courts
retirés ; troncature à N caractères (racinisation grossière). La même fonction sert au corpus et aux questions :
deux normalisations différentes rendraient les scores incomparables.
"""
from __future__ import annotations

import re
import unicodedata

MOT = re.compile(r"[a-z0-9_]+")


def _sans_accents(texte: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", texte) if not unicodedata.combining(c))


def mots(texte: str, normalisation: dict) -> list[str]:
    """Liste des termes indexables du texte, dans l'ordre, doublons compris."""
    vides = {_sans_accents(m.lower()) for m in normalisation["mots_vides"].split()}   # chaîne, voir rag.yaml
    minimum, troncature = normalisation["longueur_min"], normalisation["troncature"]
    termes = []
    for m in MOT.findall(_sans_accents(texte.lower())):
        if len(m) >= minimum and m not in vides:
            termes.append(m[:troncature])
    return termes
