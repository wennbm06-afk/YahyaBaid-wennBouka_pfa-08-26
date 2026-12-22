"""Contrôle d'accès aux données d'un apprenant (étape UI-1, 22/12/2026).

Règle : si `apprenant_id` est le pseudonyme d'un COMPTE (à la casse près), la requête doit porter une session de
ce compte (en-tête Authorization: Bearer <jeton>) : sans session, 401 ; avec la session d'un autre compte, 403.
Un identifiant sans compte garde le comportement d'avant (contrat S5 inchangé : scripts, tests, instantané de l'API).
Les comptes protègent donc leurs données sans rien changer pour les identifiants anonymes.
"""
from __future__ import annotations

from fastapi import HTTPException, Request

from pfa08.comptes.service import ServiceComptes

PREFIXE_BEARER = "bearer "


def obtenir_comptes(request: Request) -> ServiceComptes:
    """Service des comptes attaché à l'application (posé par api.app.creer_app)."""
    return request.app.state.comptes


def jeton_de(request: Request) -> str | None:
    """Jeton de l'en-tête Authorization (schéma Bearer), ou None s'il est absent ou mal formé."""
    entete = request.headers.get("authorization", "")
    if not entete.lower().startswith(PREFIXE_BEARER):
        return None
    jeton = entete[len(PREFIXE_BEARER):].strip()
    return jeton or None


def pseudonyme_connecte(request: Request) -> str:
    """Pseudonyme de la session de la requête ; 401 si elle est absente, inconnue ou expirée."""
    jeton = jeton_de(request)
    pseudonyme = obtenir_comptes(request).pseudonyme_de(jeton) if jeton else None
    if pseudonyme is None:
        raise HTTPException(401, "session absente ou expirée : se connecter", headers={"WWW-Authenticate": "Bearer"})
    return pseudonyme


def verifier_acces(request: Request, apprenant_id: str) -> None:
    """Applique la règle de l'en-tête ; ne fait rien pour un identifiant sans compte."""
    comptes = obtenir_comptes(request)
    if not comptes.est_compte(apprenant_id):
        return
    if pseudonyme_connecte(request).casefold() != apprenant_id.casefold():
        raise HTTPException(403, "ces données appartiennent à un autre compte")
