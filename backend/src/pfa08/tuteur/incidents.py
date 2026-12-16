"""Incidents de correction : soumissions dont le verdict ne porte pas sur l'apprenant (S8, B2, 16/12/2026).

Rôle : décrire l'événement enregistré quand le bac à sable rend « erreur_correcteur » ou « incident_technique »
(domain_model/sandbox.py), et contrôler le rejeu d'une telle soumission.
Règles (brief S8, étape B2) :
  * aucune mise à jour de l'estimation BKT et aucune ligne dans l'historique des réponses : l'incident ne dit
    rien de ce que sait l'apprenant ;
  * un événement horodaté est enregistré (table incident_correction en PostgreSQL), avec la version du correcteur ;
  * rejeu contrôlé : la même requête (même requete_id) peut être renvoyée et corrigée à nouveau, à condition que
    le code soit identique à celui de l'incident ; un code différent sous le même identifiant est refusé
    (RejeuNonConforme), pour qu'un incident ne serve pas à remplacer une réponse après coup. Une fois la
    requête comptée (verdict pédagogique), l'idempotence habituelle s'applique : plus aucune correction.
Ce module n'importe rien de api/ ni de FastAPI.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class IncidentCorrection:
    """Incident enregistré : identifiant, requête concernée, verdict, horodatage (UTC), cause, version du correcteur.

    competence_id est celle de l'exercice soumis (pour que l'API renvoie la décision courante du tuteur).
    detail (cause en clair) reste côté serveur : il peut citer les tests de l'exercice, jamais renvoyés.
    """

    incident_id: int
    requete_id: uuid.UUID
    competence_id: str
    verdict: str
    horodatage: datetime
    detail: str
    version_correcteur: str


class RejeuNonConforme(ValueError):
    """La requête rejouée après un incident porte un code différent de celui de l'incident."""


def controler_rejeu(requete_id: uuid.UUID, code: str, reponses_incidents: list[str]) -> None:
    """Refuse le rejeu si un incident antérieur de cette requête portait un autre code.

    Paramètres : requete_id (pour le message), code soumis, codes des incidents déjà enregistrés pour cette requête.
    Lève : RejeuNonConforme si l'un d'eux diffère du code soumis.
    """
    if any(reponse != code for reponse in reponses_incidents):
        raise RejeuNonConforme(f"la requête {requete_id} a déjà un incident avec un autre code")
