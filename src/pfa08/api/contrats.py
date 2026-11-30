"""Contrats d'échange entre modules (R11). Toute donnée qui traverse l'API est validée ici."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

NiveauAide = Literal["rappel", "indice", "explication", "correction"]


class SoumissionReponse(BaseModel):
    apprenant_id: str
    exercice_id: str
    code: str = Field(max_length=20_000)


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


class Recommandation(BaseModel):            # implémenté en S5-S6
    exercice_id: str
    politique: Literal["R0", "R1", "R2"]
    score: float
    justification: dict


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
