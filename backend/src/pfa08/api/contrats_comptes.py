"""Contrats de l'API des comptes (étape UI-1, 22/12/2026) : entrées et sorties des routes de api/routes/comptes.py.

Séparés de contrats.py (contrat figé depuis S5, inchangé). Le mot de passe n'apparaît que dans les entrées ;
aucune sortie ne contient de haché ni d'empreinte. Le jeton n'est renvoyé qu'à l'ouverture d'une session.
"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class Identifiants(BaseModel):
    pseudonyme: str = Field(min_length=1, max_length=64)
    mot_de_passe: str = Field(min_length=1, max_length=256)


class SessionPublique(BaseModel):
    pseudonyme: str = Field(description="Forme choisie à l'inscription : identifiant d'apprenant à utiliser")
    jeton: str = Field(description="À envoyer dans l'en-tête Authorization: Bearer <jeton> ; montré une seule fois")
    expire_le: datetime


class ProfilPublic(BaseModel):
    pseudonyme: str
    cree_le: datetime
    sessions_actives: int = Field(ge=0, description="Sessions non expirées du compte, celle-ci comprise")


class ChangementMotDePasse(BaseModel):
    ancien: str = Field(min_length=1, max_length=256)
    nouveau: str = Field(min_length=1, max_length=256)


class SessionVisiblePublique(BaseModel):
    """Une session ouverte du compte (GET /moi/sessions, SESSIONS-1) : ni jeton ni empreinte."""

    identifiant: str = Field(description="Désigne la session à fermer (POST /moi/sessions/{identifiant}/fermer)")
    appareil: str | None = Field(description="« navigateur · système » ; null si inconnu (session ouverte avant le 23/12/2026)")
    cree_le: datetime
    vue_le: datetime | None = Field(description="Dernière activité connue, à quelques minutes près")
    expire_le: datetime
    actuelle: bool = Field(description="Vrai pour la session qui fait cette requête")
