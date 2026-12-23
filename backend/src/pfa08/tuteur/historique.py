"""Historique détaillé des réponses d'un apprenant (HISTO-1, 23/12/2026, demande du binôme).

Rôle : décrire une réponse passée telle que le stockage la garde (ReponsePassee), puis la mettre en forme pour
GET /historique (route api/routes/historique.py) : la plus récente d'abord, avec la compétence, l'exercice
d'origine (pour une variante), l'énoncé et la marque « correction vue » (CORR-1).
Ce qui sort : le code que l'apprenant a lui-même envoyé et le verdict de son exécution (ok, echec_test, erreur,
timeout). Ce qui ne sort jamais : les tests, la solution de référence, la trace d'exécution des tests.
Seules les réponses comptées sont là : un essai fait dans le panneau de correction (POST /corrections, non compté)
et un incident technique (B2) ne sont pas des réponses.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable

from pfa08.tuteur.parcours import origine


@dataclass(frozen=True)
class ReponsePassee:
    """Une réponse comptée, telle que le stockage la garde (table interaction)."""

    exercice_id: str
    horodatage: datetime
    correct: bool
    statut_execution: str
    reponse: str


def mettre_en_forme(reponses: list[ReponsePassee], trouver: Callable[[str], dict[str, Any] | None],
                    corrections_vues: set[str]) -> list[dict[str, Any]]:
    """Réponses publiques, dans l'ordre reçu (le stockage les donne de la plus récente à la plus ancienne).

    Paramètres : reponses, du stockage ; trouver, exercice (banque ou variante) par identifiant ; corrections_vues,
        identifiants des exercices dont l'apprenant a vu la correction.
    Un exercice disparu de la banque garde sa ligne, sans compétence ni énoncé.
    """
    lignes = []
    for r in reponses:
        exercice = trouver(r.exercice_id)
        lignes.append({
            "exercice_id": r.exercice_id,
            "origine": origine(exercice) if exercice else r.exercice_id,
            "competence": exercice["competence"] if exercice else None,
            "enonce": exercice["enonce"] if exercice else None,
            "horodatage": r.horodatage.isoformat(),
            "correct": r.correct,
            "statut_execution": r.statut_execution,
            "code": r.reponse,
            "correction_vue": r.exercice_id in corrections_vues,
        })
    return lignes


def historique_detaille(tuteur, apprenant_id: str) -> list[dict[str, Any]]:
    """Les reponses_max dernières réponses comptées de l'apprenant, mises en forme (tuteur : tuteur/service.Tuteur)."""
    reponses = tuteur.stockage.reponses_passees(apprenant_id, tuteur.reponses_max)
    return mettre_en_forme(reponses, tuteur.trouver, tuteur.corrections_vues(apprenant_id))
