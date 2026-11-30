"""Bayesian Knowledge Tracing (Corbett & Anderson, 1994) — convention unique prior/posterior.

Notation (recommandation R5 de l'expertise S1) :
  L_t^-  : probabilité de maîtrise AVANT d'observer la réponse C_t (prior)      ; L_1^- = L0
  p_t    = L_t^- (1 - S) + (1 - L_t^-) G          -> prédiction de C_t, calculée AVANT la mise à jour
  L_t^+  : probabilité de maîtrise APRÈS avoir observé C_t (posterior, règle de Bayes)
           C_t = 1 : L_t^+ = L_t^- (1 - S) / p_t
           C_t = 0 : L_t^+ = L_t^- S / (L_t^- S + (1 - L_t^-)(1 - G))
  L_{t+1}^- = L_t^+ + (1 - L_t^+) T                 (transition d'apprentissage, sans oubli)

Paramètres par compétence : L0 (maîtrise initiale), T (apprentissage), G (devinette), S (glissement).
La prédiction p_t ne dépend que de C_1..C_{t-1} : c'est vérifié par tests/test_bkt.py.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
from scipy.optimize import minimize

EPS = 1e-6


@dataclass
class ParametresBKT:
    L0: float
    T: float
    G: float
    S: float

    def as_array(self):
        return np.array([self.L0, self.T, self.G, self.S])


def trace_sequence(c: np.ndarray, p: ParametresBKT) -> dict[str, np.ndarray]:
    """Déroule BKT sur UNE séquence de réponses (0/1). Renvoie prior, p_t, posterior à chaque pas."""
    n = len(c)
    prior, pred, post = np.empty(n), np.empty(n), np.empty(n)
    L = p.L0
    for t in range(n):
        prior[t] = L
        pred[t] = L * (1 - p.S) + (1 - L) * p.G          # prédiction AVANT d'utiliser c[t]
        if c[t] == 1:
            Lp = L * (1 - p.S) / pred[t]
        else:
            Lp = L * p.S / (L * p.S + (1 - L) * (1 - p.G))
        post[t] = Lp
        L = Lp + (1 - Lp) * p.T                           # prior du pas suivant
    return {"prior": prior, "p": pred, "posterior": post}


def _matrice(sequences: list[np.ndarray]):
    """Empile des séquences de longueurs variables en matrice + masque (vectorisation sur les séquences)."""
    longueur = max(len(s) for s in sequences)
    C = np.zeros((len(sequences), longueur))
    M = np.zeros((len(sequences), longueur), dtype=bool)
    for i, s in enumerate(sequences):
        C[i, :len(s)] = s
        M[i, :len(s)] = True
    return C, M


def _predire_matrice(C: np.ndarray, M: np.ndarray, theta: np.ndarray) -> np.ndarray:
    L0, T, G, S = theta
    P = np.zeros_like(C)
    L = np.full(C.shape[0], L0)
    for t in range(C.shape[1]):
        p = L * (1 - S) + (1 - L) * G
        P[:, t] = p
        c = C[:, t]
        p_c = np.clip(p, EPS, 1 - EPS)
        post = np.where(c == 1, L * (1 - S) / p_c, L * S / np.clip(L * S + (1 - L) * (1 - G), EPS, None))
        Lnext = post + (1 - post) * T
        L = np.where(M[:, t], Lnext, L)
    return P


def _nll(theta, C, M):
    P = np.clip(_predire_matrice(C, M, theta), EPS, 1 - EPS)
    ll = C * np.log(P) + (1 - C) * np.log(1 - P)
    return -ll[M].sum()


class BKT:
    """BKT à paramètres par compétence, estimé par maximum de vraisemblance (L-BFGS-B, bornes)."""

    def __init__(self, g_max=0.3, s_max=0.3, min_sequences=10, inits=None, graine=42):
        self.g_max, self.s_max, self.min_sequences, self.graine = g_max, s_max, min_sequences, graine
        self.inits = inits or [(0.4, 0.1, 0.15, 0.1), (0.2, 0.3, 0.2, 0.15), (0.7, 0.05, 0.1, 0.05)]
        self.params: dict[int, ParametresBKT] = {}
        self.global_params: ParametresBKT | None = None

    def _bornes(self):
        return [(0.01, 0.99), (0.01, 0.6), (0.01, self.g_max), (0.01, self.s_max)]

    def _ajuster(self, sequences):
        C, M = _matrice(sequences)
        meilleur = None
        for x0 in self.inits:
            x0 = np.minimum(x0, [b[1] for b in self._bornes()])
            r = minimize(_nll, x0, args=(C, M), method="L-BFGS-B", bounds=self._bornes())
            if meilleur is None or r.fun < meilleur.fun:
                meilleur = r
        return ParametresBKT(*map(float, meilleur.x))

    def fit(self, seq_par_comp: dict[int, list[np.ndarray]]):
        toutes = [s for seqs in seq_par_comp.values() for s in seqs]
        self.global_params = self._ajuster(toutes)
        for k, seqs in seq_par_comp.items():
            if len(seqs) >= self.min_sequences:
                self.params[k] = self._ajuster(seqs)
        return self

    def parametres(self, k) -> ParametresBKT:
        return self.params.get(k, self.global_params)

    def predire(self, seq_par_comp: dict[int, list[np.ndarray]]) -> dict[int, list[np.ndarray]]:
        res = {}
        for k, seqs in seq_par_comp.items():
            C, M = _matrice(seqs)
            P = _predire_matrice(C, M, self.parametres(k).as_array())
            res[k] = [P[i, :len(s)] for i, s in enumerate(seqs)]
        return res

    def exporter(self):
        return {"global": asdict(self.global_params), "par_competence": {int(k): asdict(v) for k, v in self.params.items()},
                "hyperparametres": {"g_max": self.g_max, "s_max": self.s_max, "min_sequences": self.min_sequences}}
