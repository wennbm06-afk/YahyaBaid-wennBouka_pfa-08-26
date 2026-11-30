"""Mise à jour BKT d'un état de maîtrise, pas à pas (utilisée par l'API et la simulation).

Même convention que bkt.py : p_t est calculé à partir du prior AVANT d'utiliser la réponse C_t.
"""
from __future__ import annotations

from dataclasses import dataclass

from pfa08.knowledge_tracing.bkt import ParametresBKT


@dataclass(frozen=True)
class MiseAJour:
    p_predite: float        # p_t, calculée avant la réponse
    l_posterior: float      # L_t^+
    l_prior_suivant: float  # L_{t+1}^-


def mettre_a_jour(prior: float, correct: bool, p: ParametresBKT) -> MiseAJour:
    p_t = prior * (1 - p.S) + (1 - prior) * p.G
    if correct:
        post = prior * (1 - p.S) / p_t
    else:
        post = prior * p.S / (prior * p.S + (1 - prior) * (1 - p.G))
    return MiseAJour(p_t, post, post + (1 - post) * p.T)
