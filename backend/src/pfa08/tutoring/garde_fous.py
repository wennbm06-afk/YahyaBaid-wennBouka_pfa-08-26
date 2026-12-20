"""Garde-fou du RAG (RAG-3) : aucune réponse ne contient une ligne de solution ou de test d'un exercice de la banque.

Règle du démonstrateur : l'API ne renvoie jamais les tests ni la solution d'un exercice. Le corpus (tutoriel) ne
devrait pas les contenir, mais le garde-fou ne le présume pas : il compare la réponse COMPLÈTE aux lignes protégées.
Une ligne est protégée si elle est assez longue (configs/rag.yaml, garde_fou.longueur_min_ligne) pour ne pas être
banale (« return x », « pass »). Ce module ne connaît pas la banque : les textes protégés lui sont fournis par
l'appelant (la route, RAG-4), ce qui garde tutoring/ indépendant de tuteur/.
"""
from __future__ import annotations

from collections.abc import Iterable


def lignes_protegees(textes: Iterable[str], longueur_min: int) -> frozenset[str]:
    """Lignes non triviales (espaces de début et de fin retirés) des solutions et tests fournis."""
    return frozenset(l.strip() for t in textes for l in t.splitlines() if len(l.strip()) >= longueur_min)


def contient_protege(reponse: str, protegees: frozenset[str]) -> bool:
    """Vrai si une ligne protégée apparaît dans la réponse (même au milieu d'une ligne de la réponse)."""
    return any(p in reponse for p in protegees)
