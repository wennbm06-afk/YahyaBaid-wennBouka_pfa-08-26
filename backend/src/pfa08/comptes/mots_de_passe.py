"""Hachage des mots de passe et des jetons de session (étape UI-1, 22/12/2026).

* Mot de passe : scrypt (bibliothèque standard, résistant aux attaques par force brute sur carte graphique), sel
  aléatoire de 16 octets par compte, paramètres lus dans configs/demonstrateur.yaml (section comptes.scrypt) et
  écrits dans le haché lui-même : « scrypt$n$r$p$sel$cle » (hexadécimal). Un changement de paramètres n'invalide
  donc pas les comptes existants. La comparaison est faite en temps constant.
* Jeton de session : 32 octets aléatoires (secrets), envoyés une seule fois au client ; seule son empreinte SHA-256
  est conservée, si bien qu'une fuite de la base ne donne aucune session utilisable.
Le mot de passe en clair n'est ni conservé ni journalisé.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets

PREFIXE = "scrypt"
OCTETS_SEL = 16
OCTETS_JETON = 32


def hacher(mot_de_passe: str, parametres: dict) -> str:
    """Haché scrypt du mot de passe, avec un sel neuf et les paramètres donnés (n, r, p, longueur_cle)."""
    sel = secrets.token_bytes(OCTETS_SEL)
    n, r, p, longueur = parametres["n"], parametres["r"], parametres["p"], parametres["longueur_cle"]
    cle = hashlib.scrypt(mot_de_passe.encode("utf-8"), salt=sel, n=n, r=r, p=p, dklen=longueur,
                         maxmem=_memoire(n, r, p))
    return f"{PREFIXE}${n}${r}${p}${sel.hex()}${cle.hex()}"


def verifier(mot_de_passe: str, hache: str) -> bool:
    """Vrai si le mot de passe correspond au haché (paramètres relus dans le haché) ; faux si le haché est illisible."""
    try:
        prefixe, n, r, p, sel, cle = hache.split("$")
        n, r, p = int(n), int(r), int(p)
        attendue = bytes.fromhex(cle)
        calculee = hashlib.scrypt(mot_de_passe.encode("utf-8"), salt=bytes.fromhex(sel), n=n, r=r, p=p,
                                  dklen=len(attendue), maxmem=_memoire(n, r, p))
    except (ValueError, TypeError):
        return False
    return prefixe == PREFIXE and hmac.compare_digest(calculee, attendue)


def _memoire(n: int, r: int, p: int) -> int:
    """Mémoire nécessaire à scrypt (128 · n · r · p octets), avec une marge : la valeur par défaut est trop basse."""
    return 2 * 128 * n * r * p + 1024 * 1024


def nouveau_jeton() -> str:
    """Jeton de session aléatoire, en base64 adaptée aux URL (43 caractères)."""
    return secrets.token_urlsafe(OCTETS_JETON)


def empreinte_jeton(jeton: str) -> str:
    """Empreinte SHA-256 (hexadécimal) d'un jeton : seule forme conservée par le stockage."""
    return hashlib.sha256(jeton.encode("utf-8")).hexdigest()
