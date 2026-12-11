"""Contrats d'échange entre modules (R11). Toute donnée qui traverse l'API est validée ici."""
from __future__ import annotations

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from pfa08.recommendation.politiques import POLITIQUES

NiveauAide = Literal["rappel", "indice", "explication", "correction"]
# Noms de politiques acceptés (P0, P1, P2 depuis S6) : dérivés de politiques.POLITIQUES pour n'avoir qu'une source.
# Literal[tuple] équivaut à Literal["P0", "P1", "P2"] ; les anciens noms R0-R2 sont refusés (422).
NomPolitique = Literal[POLITIQUES]


class SoumissionReponse(BaseModel):
    apprenant_id: str
    exercice_id: str
    code: str = Field(max_length=20_000)
    requete_id: UUID | None = Field(None, description="Clé d'idempotence : la même requête rejouée n'est comptée qu'une fois")


class EtatMaitrise(BaseModel):
    competence_id: str
    p_predite: float = Field(ge=0, le=1, description="p_t calculée AVANT la réponse")
    l_posterior: float = Field(ge=0, le=1, description="L_t^+ après la réponse")
    l_prior_suivant: float = Field(ge=0, le=1, description="L_{t+1}^- après transition")
    modele: str


class ResultatInteraction(BaseModel):
    interaction_id: int
    correct: bool
    statut_execution: Literal["ok", "echec_test", "erreur", "timeout"]
    maitrise: EtatMaitrise


class Recommandation(BaseModel):            # implémenté en S5
    statut: Literal["ok", "termine", "aucun_candidat"]
    politique: NomPolitique
    exercice_id: str | None = None
    score: float | None = None
    justification: dict = Field(default_factory=dict)


class DemandeAide(BaseModel):               # implémenté en S7-S8
    apprenant_id: str
    question: str
    niveau_aide: NiveauAide
    exercice_id: str | None = None


class Citation(BaseModel):
    document: str
    version: str
    passage_id: str


class ReponseAide(BaseModel):
    reponse: str
    citations: list[Citation]
    abstention: bool
