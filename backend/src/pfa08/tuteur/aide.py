"""Construction de l'assistant d'aide (RAG, temps 1) pour l'application : corpus, configuration et textes protégés.

Rôle : seul point où le RAG (pfa08.tutoring, qui ne dépend ni de l'API ni du suivi) rencontre la banque
d'exercices. Les solutions et les tests de la banque y deviennent les textes protégés du garde-fou : une réponse
qui en contient une ligne non triviale est refusée (abstention). Aucune donnée de l'apprenant n'entre ici.
Temps 2 (RAG-6) : si la section modele de configs/rag.yaml est active, un rédacteur (modèle local Ollama) est ajouté.
RAG-9 : si recherche.sens.poids ou seuil_similarite est non nul, l'index de sens (modèle local d'encodage) est
chargé ; s'il est indisponible (modèle non téléchargé), l'application refuse de démarrer plutôt que de répondre
avec une autre recherche que celle qui a été évaluée.
Jalons : RAG-4, route POST /aide ; RAG-6, modèle local (journal du 20/12/2026) ; RAG-9 (22/12/2026).
"""
from __future__ import annotations

from pfa08.tuteur.banque import charger_banque_demonstrateur
from pfa08.tutoring.corpus import charger_corpus, lire_config
from pfa08.tutoring.modele import ClientOllama
from pfa08.tutoring.redaction import Redacteur
from pfa08.tutoring.reponse import AssistantAide
from pfa08.tutoring.sens import IndexSens


def textes_proteges() -> list[str]:
    """Solutions et tests de tous les exercices de la banque du démonstrateur (jamais renvoyés par l'API)."""
    return [e[cle] for e in charger_banque_demonstrateur() for cle in ("solution", "tests") if e.get(cle)]


def charger_redacteur(config: dict) -> Redacteur | None:
    """Rédacteur du temps 2 si modele.actif est vrai, sinon None (temps 1 seul).

    Lève : AdresseNonLocale si l'adresse du modèle n'est pas la machine locale ; ValueError si le nom manque.
    Le serveur n'est pas contacté ici : s'il est arrêté, chaque réponse se replie sur le temps 1.
    """
    modele = config["modele"]
    return Redacteur(modele, ClientOllama(modele)) if modele["actif"] else None


def charger_sens(config: dict, corpus) -> IndexSens | None:
    """Index de sens si la configuration s'en sert (poids ou seuil non nul), sinon None (recherche par mots seule).

    Lève : ModeleSensIndisponible si le modèle n'est pas téléchargé (scripts/telecharger_modele_sens.py).
    """
    sens = config["recherche"].get("sens") or {}
    if not (sens.get("poids", 0) or sens.get("seuil_similarite", 0)):
        return None
    return IndexSens(corpus, sens)


def charger_assistant() -> AssistantAide:
    """Assistant du temps 1, avec le corpus contrôlé par empreintes et le seuil de configs/rag.yaml.

    Lève : CorpusAltere si un fichier du corpus diffère du manifeste ; ValueError si le seuil n'est pas fixé.
    L'application refuse alors de démarrer plutôt que de répondre à partir d'un corpus non approuvé.
    """
    config = lire_config()
    corpus = charger_corpus(config)
    return AssistantAide(config, corpus, textes_proteges=textes_proteges(), redacteur=charger_redacteur(config),
                         sens=charger_sens(config, corpus))
