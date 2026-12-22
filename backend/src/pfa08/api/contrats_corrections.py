"""Contrats des routes de correction (CORR-1, 22/12/2026) : POST /corrections et POST /essais.

Séparés de contrats.py (contrat figé depuis S5), qui reste inchangé. Seule POST /corrections renvoie une
solution, à la demande de l'apprenant, et jamais les tests ; aucune autre route n'en renvoie
(tests/test_liste_blanche.py, tests/test_corrections.py).
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from pfa08.api.contrats import Verdict


class DemandeCorrection(BaseModel):
    apprenant_id: str
    exercice_id: str


class CorrectionPublique(BaseModel):
    exercice_id: str
    competence_id: str
    solution: str = Field(description="Solution de référence de l'exercice ; les tests ne sont jamais renvoyés")
    exercice_similaire: str | None = Field(
        description="Autre exercice de la même compétence à faire pour valider ; None s'il n'en reste aucun")


class DemandeEssai(BaseModel):
    apprenant_id: str
    exercice_id: str
    code: str = Field(max_length=20_000)


class ResultatEssai(BaseModel):
    correct: bool | None = Field(description="None si le verdict ne porte pas sur la réponse (incident)")
    statut_execution: Literal["ok", "echec_test", "erreur", "timeout", "erreur_correcteur", "incident_technique"]
    verdict: Verdict
    compte: Literal[False] = Field(False, description="Toujours faux : un essai n'est ni enregistré ni compté")
