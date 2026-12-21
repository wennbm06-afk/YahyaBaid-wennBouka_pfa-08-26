"""Limites et moteur de l'exécution isolée d'une soumission (section bac_a_sable de configs/demonstrateur.yaml).

Sortie de tuteur/service.py le 20/12/2026 (E8.2) pour garder ce fichier sous 300 lignes ; service.py la réexporte,
les imports existants (from pfa08.tuteur.service import LimitesBacASable) restent valables.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LimitesBacASable:
    """Limites de l'exécution isolée d'une soumission (section bac_a_sable de configs/demonstrateur.yaml).

    limite_temps_s : limite pédagogique par défaut (s), temps laissé au code de l'apprenant et aux tests ; un
        exercice peut la remplacer par sa propre clé limite_temps_s ;
    marge_technique_s : temps laissé à l'interpréteur pour démarrer (s) ; au-delà, incident technique ;
    cpu_s : temps processeur maximal (s, Linux) ; memoire_mo : mémoire maximale (Mo, Linux).
    Sous Windows, seuls les deux délais s'appliquent (sandbox.py).
    moteur : « processus » (sandbox.py, démonstrateur) ou « conteneur » (sandbox_conteneur.py, E8.2, réglages dans
        conteneur) ; la bascule du démonstrateur attend la décision de l'encadrant (E8.6).
    """

    limite_temps_s: float
    marge_technique_s: float
    cpu_s: int
    memoire_mo: int
    moteur: str = "processus"
    conteneur: dict | None = None

    def __post_init__(self):
        if self.moteur not in ("processus", "conteneur"):
            raise ValueError(f"moteur de bac à sable inconnu : {self.moteur!r}")
        if self.moteur == "conteneur" and not self.conteneur:
            raise ValueError("moteur « conteneur » sans réglages (bac_a_sable.conteneur)")
