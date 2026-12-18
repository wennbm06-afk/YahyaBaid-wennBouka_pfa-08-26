"""Relance des tests après un incident technique du poste (18/12/2026, à la demande du binôme).

Sur un poste saturé, l'interpréteur peut ne pas démarrer dans la marge technique : le bac à sable classe alors la
soumission « incident_technique » (S8, B2), sans interaction ni mise à jour BKT. Ce n'est pas ce que vérifient les
tests qui attendent un verdict pédagogique : ces aides les relancent, comme le rejeu contrôlé de B2 (même
identifiant de requête, même code), au plus ESSAIS_APRES_INCIDENT fois.
Les tests qui PROVOQUENT un incident (monkeypatch) n'utilisent pas ces aides : l'incident y est le résultat attendu.
"""
from __future__ import annotations

import uuid
from typing import Any

from pfa08.domain_model.sandbox import ResultatExecution, executer

ESSAIS_APRES_INCIDENT = 3       # exécutions au plus de la même requête quand le poste renvoie un incident technique
INCIDENT = "incident_technique"


def executer_stable(code: str, tests: str, **options: Any) -> ResultatExecution:
    """sandbox.executer, relancé après un incident technique du poste."""
    for _ in range(ESSAIS_APRES_INCIDENT):
        r = executer(code, tests, **options)
        if r.verdict != INCIDENT:
            break
    return r


def soumettre_stable(tuteur, apprenant: str, exercice_id: str, code: str, requete_id: uuid.UUID | None = None):
    """Tuteur.soumettre, rejoué (même requête, même code) après un incident technique du poste."""
    requete_id = requete_id or uuid.uuid4()
    for _ in range(ESSAIS_APRES_INCIDENT):
        e = tuteur.soumettre(apprenant, exercice_id, code, requete_id)
        if getattr(e, "verdict", None) != INCIDENT:
            break
    return e


def poster_stable(client, corps: dict[str, Any], rejouer_incidents: bool = True):
    """POST /interactions ; après un incident technique, rejoue le même corps (même requete_id).

    Un requete_id est ajouté s'il manque, pour que le rejeu porte bien sur la même requête.
    rejouer_incidents=False : un seul envoi (tests qui provoquent l'incident). Renvoie la dernière réponse HTTP.
    """
    corps = {**corps, "requete_id": str(corps.get("requete_id") or uuid.uuid4())}
    for _ in range(ESSAIS_APRES_INCIDENT if rejouer_incidents else 1):
        r = client.post("/interactions", json=corps)
        if r.status_code != 200 or r.json().get("verdict") != INCIDENT:
            break
    return r
