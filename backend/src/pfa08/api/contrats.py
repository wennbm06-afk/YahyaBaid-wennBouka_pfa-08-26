"""Contrats d'échange entre modules (R11). Toute donnée qui traverse l'API est validée ici."""
from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from pfa08.recommendation.politiques import POLITIQUES

NiveauAide = Literal["rappel", "indice", "explication", "correction"]
# Noms de politiques acceptés (P0, P1, P2 depuis S6) : dérivés de politiques.POLITIQUES pour n'avoir qu'une source.
# Literal[tuple] équivaut à Literal["P0", "P1", "P2"] ; les anciens noms R0-R2 sont refusés (422).
NomPolitique = Literal[POLITIQUES]
# Verdict de correction (S8, B2, 16/12/2026 ; domain_model/sandbox.py). Les trois premiers portent sur la réponse
# de l'apprenant et mettent l'estimation BKT à jour ; les deux derniers sont des incidents, sans mise à jour.
Verdict = Literal["correct", "incorrect", "temps_depasse", "erreur_correcteur", "incident_technique"]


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
    # B3 (17/12/2026) : version de l'état ; None pour un état enregistré avant le versionnement.
    config_bkt: str | None = Field(None, description="Empreinte de la configuration de suivi qui a produit l'état")
    version_correcteur: str | None = Field(None, description="Version du correcteur qui a jugé la réponse")


class IncidentPublic(BaseModel):            # S8, B2 (16/12/2026)
    """Incident de correction tel que l'apprenant le voit : sans la cause détaillée (qui peut citer les tests)."""
    incident_id: int
    horodatage: datetime
    rejouable: bool = Field(description="La même requête (même requete_id, même code) peut être renvoyée")


class ResultatInteraction(BaseModel):
    interaction_id: int | None = Field(description="Interaction comptée ; None pour un incident")
    correct: bool | None = Field(description="Réponse juste ou non ; None si le verdict ne porte pas sur l'apprenant")
    statut_execution: Literal["ok", "echec_test", "erreur", "timeout", "erreur_correcteur", "incident_technique"]
    verdict: Verdict
    maitrise: EtatMaitrise | None = Field(description="Mise à jour BKT ; None pour un incident (aucune mise à jour)")
    # B1 (16/12/2026) : décision du tuteur, distincte de l'estimation BKT (maitrise.l_prior_suivant).
    declaree_maitrisee: bool = Field(description="Le tuteur déclare la compétence maîtrisée après cette réponse "
                                                 "(règle de décision du tuteur, calculée au moment de la réponse)")
    incident: IncidentPublic | None = None


class DemandeRecommandation(BaseModel):      # S8, B3 (17/12/2026) : POST /recommandations
    """Demande d'une recommandation, émise une seule fois par identifiant (idempotente)."""
    apprenant_id: str
    politique: NomPolitique = "P2"
    objectif: str | None = Field(None, description="Compétence choisie par l'apprenant ; absente : le tuteur choisit")
    emission_id: UUID = Field(description="Identifiant choisi par le client : la même émission renvoyée rend la même "
                                          "réponse, sans nouvel enregistrement")


class PrerequisPropose(BaseModel):          # objectif choisi par l'apprenant (13/12/2026)
    """Prérequis du chemin vers l'objectif que le tuteur propose de consolider (sans l'imposer)."""
    competence: str
    maitrise: float
    exercice_id: str
    score: float
    direct: bool


class Recommandation(BaseModel):            # implémenté en S5 ; objectif ajouté le 13/12/2026
    """Recommandation du tuteur. Sans objectif : comportement S5. Avec objectif : exercice de l'objectif,
    statut "objectif_atteint" s'il est déjà maîtrisé, et prérequis proposés (vide sinon)."""
    statut: Literal["ok", "termine", "aucun_candidat", "objectif_atteint"]
    politique: NomPolitique
    exercice_id: str | None = None
    score: float | None = None
    justification: dict = Field(default_factory=dict)
    objectif: str | None = None
    prerequis_proposes: list[PrerequisPropose] = Field(default_factory=list)


class Prerequis(BaseModel):                  # étape 3 (11/12/2026) : GET /competences
    """Arc du graphe vers une compétence ; bloquant = vrai seulement s'il bloque dans le mode du démonstrateur."""
    source: str
    type: Literal["obligatoire", "recommandee", "approfondissement"]
    statut: str
    bloquant: bool


class CompetencePublique(BaseModel):
    """Compétence du référentiel telle que l'interface apprenant l'affiche."""
    id: str
    nom: str
    niveau: int
    noyau: bool = Field(description="Vrai si la compétence fait partie du noyau de 15 utilisé par le démonstrateur")
    description: str
    prerequis: list[Prerequis]


class ReferentielPublic(BaseModel):
    """Réponse de GET /competences : référentiel et paramètres d'affichage de la maîtrise."""
    seuil_maitrise: float = Field(ge=0, le=1, description="Seuil de maîtrise (K_ref : 0,95)")
    maitrise_initiale: float = Field(ge=0, le=1, description="L0 : maîtrise supposée d'une compétence jamais travaillée")
    competences: list[CompetencePublique]


class ExercicePublic(BaseModel):
    """Exercice renvoyé à l'apprenant : énoncé et métadonnées, JAMAIS les tests ni la solution.

    Double protection : la vue est construite par liste blanche (tuteur/catalogue.py) et ce modèle n'a pas de
    champ tests ni solution (Pydantic ignore tout champ non déclaré).
    """
    id: str
    competence: str
    prerequis_mobilises: list[str] = Field(default_factory=list)
    difficulte: int = Field(ge=1, le=3)
    type: str
    enonce: str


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
