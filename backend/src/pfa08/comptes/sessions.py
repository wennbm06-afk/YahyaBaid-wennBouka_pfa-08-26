"""Sessions visibles par leur titulaire (SESSIONS-1, 23/12/2026, demande du binôme : « je dois voir les appareils où
je suis connecté, et que ma session actuelle est ouverte »).

Rôle : ce qui peut être montré d'une session sans rien livrer qui permette de l'usurper.
  * identifiant public : 16 caractères tirés d'un SHA-256 de l'empreinte du jeton, et non l'empreinte elle-même
    (qui est la clé de la table) ni le jeton ; il ne sert qu'à désigner une session à fermer ;
  * appareil : un libellé grossier « navigateur · système » tiré de l'en-tête User-Agent à l'ouverture de la session.
    Seul ce libellé est gardé : ni l'en-tête complet, ni l'adresse IP (aucune donnée personnelle, protocole R11).
MOBILE-1 (24/12/2026) : l'application mobile (mobile/, Expo) s'annonce « PFA08Mobile/<version> (<système>) » ; elle
apparaît comme « Application mobile · Android » ou « · iPhone » au lieu d'un appareil inconnu.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime

LONGUEUR_IDENTIFIANT = 16
PREFIXE_IDENTIFIANT = b"pfa08-session:"

# Ordre important : l'application mobile d'abord (son en-tête peut contenir d'autres noms) ; Edge et Opera
# annoncent aussi « Chrome », Chrome annonce aussi « Safari ».
NAVIGATEURS = (("PFA08Mobile/", "Application mobile"), ("Edg/", "Edge"), ("OPR/", "Opera"), ("Firefox/", "Firefox"), ("FxiOS/", "Firefox"),
               ("CriOS/", "Chrome"), ("Chrome/", "Chrome"), ("Safari/", "Safari"))
# Android annonce aussi « Linux », un iPhone annonce aussi « Mac OS X ».
SYSTEMES = (("Windows", "Windows"), ("Android", "Android"), ("iPhone", "iPhone"), ("iPad", "iPad"),
            ("CrOS", "ChromeOS"), ("Mac OS X", "macOS"), ("Macintosh", "macOS"), ("Linux", "Linux"))


@dataclass(frozen=True)
class SessionVisible:
    """Une session ouverte, telle que son titulaire la voit (GET /moi/sessions)."""

    identifiant: str
    appareil: str | None        # None : session ouverte avant SESSIONS-1, ou navigateur non reconnu
    cree_le: datetime
    vue_le: datetime | None     # dernière activité connue (mise à jour au plus toutes les `activite_pas_s` secondes)
    expire_le: datetime
    actuelle: bool              # vrai pour la session qui fait la requête


def identifiant_public(empreinte: str) -> str:
    """Identifiant montré au client pour désigner une session ; ne permet pas de retrouver l'empreinte."""
    return hashlib.sha256(PREFIXE_IDENTIFIANT + empreinte.encode("ascii")).hexdigest()[:LONGUEUR_IDENTIFIANT]


def _premier(texte: str, table: tuple[tuple[str, str], ...]) -> str | None:
    return next((nom for motif, nom in table if motif in texte), None)


def libelle_appareil(user_agent: str | None) -> str | None:
    """« Chrome · Windows », « Firefox · Android »… ; None si ni le navigateur ni le système ne sont reconnus."""
    if not user_agent:
        return None
    navigateur, systeme = _premier(user_agent, NAVIGATEURS), _premier(user_agent, SYSTEMES)
    if navigateur is None and systeme is None:
        return None
    return " · ".join(x for x in (navigateur, systeme) if x)
