"""Construction de l'assistant d'aide (RAG, temps 1) pour l'application : corpus, configuration et textes protégés.

Rôle : seul point où le RAG (pfa08.tutoring, qui ne dépend ni de l'API ni du suivi) rencontre la banque
d'exercices. Les solutions et les tests de la banque y deviennent les textes protégés du garde-fou : une réponse
qui en contient une ligne non triviale est refusée (abstention). Aucune donnée de l'apprenant n'entre ici.
Jalon : RAG-4, route POST /aide (journal du 20/12/2026).
"""
from __future__ import annotations

from pfa08.tuteur.banque import charger_banque_demonstrateur
from pfa08.tutoring.corpus import lire_config
from pfa08.tutoring.reponse import AssistantAide


def textes_proteges() -> list[str]:
    """Solutions et tests de tous les exercices de la banque du démonstrateur (jamais renvoyés par l'API)."""
    return [e[cle] for e in charger_banque_demonstrateur() for cle in ("solution", "tests") if e.get(cle)]


def charger_assistant() -> AssistantAide:
    """Assistant du temps 1, avec le corpus contrôlé par empreintes et le seuil de configs/rag.yaml.

    Lève : CorpusAltere si un fichier du corpus diffère du manifeste ; ValueError si le seuil n'est pas fixé.
    L'application refuse alors de démarrer plutôt que de répondre à partir d'un corpus non approuvé.
    """
    return AssistantAide(lire_config(), textes_proteges=textes_proteges())
