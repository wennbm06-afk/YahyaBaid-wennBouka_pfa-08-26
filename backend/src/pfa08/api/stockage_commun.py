"""Éléments communs aux deux stockages du démonstrateur : enregistrement d'une interaction, pseudonymes.

Séparé de stockage.py le 17/12/2026 (S8, étape B3), quand le versionnement des états et l'émission idempotente
des recommandations auraient porté stockage.py à près de 300 lignes. Contenu inchangé, sauf le champ version.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass

from pfa08.knowledge_tracing.etat import MiseAJour
from pfa08.tuteur.version_etat import VersionEtat

ESPACE_PSEUDO = uuid.UUID("6f1c2a52-6a0e-4f4c-9a39-08d1c0d2f3a1")


def uuid_apprenant(pseudonyme: str) -> uuid.UUID:
    return uuid.uuid5(ESPACE_PSEUDO, pseudonyme)


@dataclass
class Enregistrement:
    interaction_id: int
    correct: bool
    statut_execution: str
    competence_id: str
    maj: MiseAJour
    modele: str
    rejoue: bool = False        # vrai si la requête avait déjà été enregistrée (idempotence)
    # B3 (17/12/2026) : origine de l'état ; None pour un état enregistré avant le versionnement.
    version: VersionEtat | None = None
