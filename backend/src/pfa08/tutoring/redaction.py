"""Rédaction de la réponse par le modèle local (RAG, temps 2 ; étape RAG-6), à partir des seuls passages retrouvés.

Rôle : composer ce qui est envoyé au modèle (consigne générale, consigne du niveau d'aide, passages cités, question)
et lui demander une réponse. Ce qui est envoyé : la question et des passages du corpus approuvé ; jamais
l'identifiant de l'apprenant, son code, son état, ni un texte de la banque d'exercices.
La recherche, la règle d'abstention et le garde-fou restent ceux du temps 1 (reponse.py) : le modèle ne rédige que
lorsqu'il y a des passages au-dessus du seuil, et sa réponse passe le même garde-fou.
Toutes les consignes et limites sont dans la section modele de configs/rag.yaml.
"""
from __future__ import annotations

from typing import Protocol

from pfa08.tutoring.corpus import Passage


class Generateur(Protocol):
    """Ce que la rédaction attend d'un client de modèle (ClientOllama, ou un faux client dans les tests)."""

    def generer(self, consigne: str, texte: str, jetons_max: int) -> str: ...


def _extrait(passage: Passage, maximum: int) -> str:
    texte = passage.texte.strip()
    return texte if len(texte) <= maximum else texte[:maximum].rsplit(None, 1)[0] + " …"


def composer(config: dict, question: str, niveau: str, passages: list[Passage]) -> tuple[str, str]:
    """(consigne, texte) envoyés au modèle. `config` est la section modele de configs/rag.yaml."""
    consigne = config["consigne_systeme"].strip() + "\n" + config["consignes_niveau"][niveau].strip()
    blocs = [f"[{p.passage_id}] {p.titre}\n{_extrait(p, config['caracteres_par_passage'])}" for p in passages]
    texte = "Extraits du tutoriel :\n\n" + "\n\n".join(blocs) + f"\n\nQuestion de l'élève : {question.strip()}"
    return consigne, texte


class Redacteur:
    """Rédige une réponse au niveau d'aide demandé, à partir des passages ; lève si le modèle est indisponible."""

    def __init__(self, config: dict, client: Generateur):
        self.config = config
        self.client = client

    def rediger(self, question: str, niveau: str, passages: list[Passage]) -> str:
        consigne, texte = composer(self.config, question, niveau, passages)
        return self.client.generer(consigne, texte, self.config["jetons_max"][niveau])
