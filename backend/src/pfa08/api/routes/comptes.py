"""Routes des comptes : inscription, connexion, déconnexion, profil (étape UI-1, 22/12/2026).

  POST /comptes                     inscription ; 201 + session ; 409 pseudonyme pris ; 422 saisie invalide
  POST /sessions                    connexion ; 200 + session ; 401 identifiants faux ; 429 trop de tentatives
  POST /sessions/deconnexion        ferme la session de la requête ; 204 (même si elle était déjà fermée)
  GET  /moi                         profil du compte connecté ; 401 sans session
  POST /moi/mot-de-passe            change le mot de passe ; ferme les autres sessions ; 204 ; 401 ancien faux
  POST /moi/deconnexion-partout     ferme toutes les sessions du compte ; 204
  GET  /moi/sessions                sessions ouvertes du compte, celle de la requête marquée (SESSIONS-1, 23/12/2026)
  POST /moi/sessions/{id}/fermer    ferme une session du compte ; 204 ; 404 si aucune ne porte cet identifiant
  POST /moi/deconnexion-autres      ferme toutes les sessions du compte sauf celle de la requête ; 204
L'appareil d'une session (« navigateur · système ») est tiré de l'en-tête User-Agent à l'ouverture ; seul ce
libellé est gardé (pfa08/comptes/sessions.py).
Logique dans pfa08/comptes/service.py ; contrats dans api/contrats_comptes.py. Le mot de passe n'est jamais
journalisé ni renvoyé.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from pfa08.api.acces import jeton_de, obtenir_comptes, pseudonyme_connecte
from pfa08.api.contrats_comptes import (ChangementMotDePasse, Identifiants, ProfilPublic, SessionPublique,
                                        SessionVisiblePublique)
from pfa08.comptes.service import (IdentifiantsInvalides, MotDePasseInvalide, PseudonymeInvalide, PseudonymePris,
                                   ServiceComptes, SessionOuverte, TropDeTentatives)
from pfa08.comptes.sessions import libelle_appareil

router = APIRouter(tags=["comptes"])


def _appareil(request: Request) -> str | None:
    return libelle_appareil(request.headers.get("user-agent"))


def _publique(s: SessionOuverte) -> SessionPublique:
    return SessionPublique(pseudonyme=s.pseudonyme, jeton=s.jeton, expire_le=s.expire_le)


@router.post("/comptes", response_model=SessionPublique, status_code=201)
def inscrire(d: Identifiants, request: Request, comptes: ServiceComptes = Depends(obtenir_comptes)) -> SessionPublique:
    """Crée un compte au pseudonyme unique (à la casse près) et ouvre sa première session."""
    try:
        return _publique(comptes.inscrire(d.pseudonyme, d.mot_de_passe, _appareil(request)))
    except (PseudonymeInvalide, MotDePasseInvalide) as e:
        raise HTTPException(422, str(e)) from None
    except PseudonymePris as e:
        raise HTTPException(409, str(e)) from None


@router.post("/sessions", response_model=SessionPublique)
def connecter(d: Identifiants, request: Request, comptes: ServiceComptes = Depends(obtenir_comptes)) -> SessionPublique:
    """Ouvre une session ; le message d'échec ne dit pas si c'est le pseudonyme ou le mot de passe qui est faux."""
    try:
        return _publique(comptes.connecter(d.pseudonyme, d.mot_de_passe, _appareil(request)))
    except IdentifiantsInvalides as e:
        raise HTTPException(401, str(e)) from None
    except TropDeTentatives as e:
        raise HTTPException(429, str(e), headers={"Retry-After": str(e.attente_s)}) from None


@router.post("/sessions/deconnexion", status_code=204)
def deconnecter(request: Request, comptes: ServiceComptes = Depends(obtenir_comptes)) -> Response:
    """Ferme la session de la requête ; sans session valide, ne fait rien (déconnexion toujours possible)."""
    jeton = jeton_de(request)
    if jeton:
        comptes.deconnecter(jeton)
    return Response(status_code=204)


@router.get("/moi", response_model=ProfilPublic)
def profil(request: Request, comptes: ServiceComptes = Depends(obtenir_comptes)) -> ProfilPublic:
    """Profil du compte connecté : pseudonyme, date de création, nombre de sessions ouvertes."""
    p = comptes.profil(pseudonyme_connecte(request))
    return ProfilPublic(pseudonyme=p.pseudonyme, cree_le=p.cree_le, sessions_actives=p.sessions_actives)


@router.post("/moi/mot-de-passe", status_code=204)
def changer_mot_de_passe(d: ChangementMotDePasse, request: Request,
                         comptes: ServiceComptes = Depends(obtenir_comptes)) -> Response:
    """Change le mot de passe (ancien exigé) ; les autres sessions du compte sont fermées."""
    pseudonyme = pseudonyme_connecte(request)
    try:
        comptes.changer_mot_de_passe(pseudonyme, jeton_de(request) or "", d.ancien, d.nouveau)
    except IdentifiantsInvalides as e:
        raise HTTPException(401, str(e)) from None
    except MotDePasseInvalide as e:
        raise HTTPException(422, str(e)) from None
    return Response(status_code=204)


@router.post("/moi/deconnexion-partout", status_code=204)
def deconnecter_partout(request: Request, comptes: ServiceComptes = Depends(obtenir_comptes)) -> Response:
    """Ferme toutes les sessions du compte connecté, celle-ci comprise."""
    comptes.deconnecter_partout(pseudonyme_connecte(request))
    return Response(status_code=204)


@router.get("/moi/sessions", response_model=list[SessionVisiblePublique])
def sessions(request: Request, comptes: ServiceComptes = Depends(obtenir_comptes)) -> list[SessionVisiblePublique]:
    """Sessions ouvertes du compte connecté : celle de la requête d'abord, puis la plus récemment active."""
    pseudonyme = pseudonyme_connecte(request)
    return [SessionVisiblePublique(**s.__dict__) for s in comptes.sessions(pseudonyme, jeton_de(request) or "")]


@router.post("/moi/sessions/{identifiant}/fermer", status_code=204)
def fermer_session(identifiant: str, request: Request, comptes: ServiceComptes = Depends(obtenir_comptes)) -> Response:
    """Ferme une session du compte connecté (un autre appareil, ou celle-ci) ; 404 si l'identifiant est inconnu."""
    if not comptes.fermer_session(pseudonyme_connecte(request), identifiant):
        raise HTTPException(404, "aucune session ouverte de ce compte ne porte cet identifiant")
    return Response(status_code=204)


@router.post("/moi/deconnexion-autres", status_code=204)
def deconnecter_autres(request: Request, comptes: ServiceComptes = Depends(obtenir_comptes)) -> Response:
    """Ferme toutes les sessions du compte connecté sauf celle de la requête."""
    comptes.deconnecter_autres(pseudonyme_connecte(request), jeton_de(request) or "")
    return Response(status_code=204)
