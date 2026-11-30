"""Deep Knowledge Tracing compact (Piech et al., 2015) — version causale AU NIVEAU DE LA TENTATIVE.

Unité de séquence = l'événement (une commande `order_id` d'un apprenant), et non la ligne.
Une commande rattachée à plusieurs compétences produit plusieurs lignes ; elles partagent :
  * le même état antérieur h_e, calculé uniquement à partir des événements 1..e-1 ;
  * une seule mise à jour, appliquée APRÈS que toutes leurs prédictions ont été produites.

Encodage de l'entrée au pas e (description de l'événement e-1) :
  x_e[k]       = 1/|K_{e-1}|  pour chaque compétence k de l'événement e-1 si la réponse est fausse
  x_e[V + k]   = 1/|K_{e-1}|  si la réponse est juste
  x_1 = 0 (début de séquence).
L'encodage est un ensemble : l'ordre interne des lignes d'une commande n'a aucun effet.

Prédiction : p(e, k) = sigmoid(W h_e + b)[k] pour chaque compétence k de l'événement e,
avec h_e = GRU(x_e, h_{e-1}). La réponse C_e n'entre dans le réseau qu'au pas e+1.

Vocabulaire : construit sur l'ENTRAÎNEMENT uniquement ; une compétence vue par moins de
`min_apprenants` apprenants d'entraînement, ou absente de l'entraînement, est codée INCONNUE (indice 0).
"""
from __future__ import annotations

import copy
import math
from dataclasses import dataclass

import numpy as np
import pandas as pd
import torch
from torch import nn


@dataclass
class SequenceEvenements:
    user_id: int
    competences: list[np.ndarray]     # indices de vocabulaire par événement
    correct: np.ndarray               # 0/1 par événement (cohérent entre lignes, vérifié)
    index_lignes: list[np.ndarray]    # index des lignes du DataFrame d'origine, alignés sur competences


class Vocabulaire:
    def __init__(self, min_apprenants: int = 10):
        self.min_apprenants = min_apprenants

    def fit(self, train: pd.DataFrame):
        n = train.groupby("skill_id")["user_id"].nunique()
        retenues = sorted(n[n >= self.min_apprenants].index)
        self.index_ = {int(k): i + 1 for i, k in enumerate(retenues)}   # 0 = INCONNUE
        self.taille = len(retenues) + 1
        return self

    def __call__(self, skill_id) -> int:
        return self.index_.get(int(skill_id), 0)


def construire_sequences(df: pd.DataFrame, vocab: Vocabulaire) -> list[SequenceEvenements]:
    """df trié par (user_id, order_id). Vérifie la cohérence de la cible entre lignes d'un événement."""
    seqs = []
    for u, gu in df.groupby("user_id", sort=True):
        comps, corr, idx = [], [], []
        for _, ge in gu.groupby("order_id", sort=True):
            c = ge["correct"].to_numpy()
            if (c != c[0]).any():
                raise ValueError(f"cible incohérente dans l'événement de l'apprenant {u}")
            comps.append(np.array([vocab(k) for k in ge["skill_id"]], dtype=np.int64))
            corr.append(int(c[0]))
            idx.append(ge.index.to_numpy())
        seqs.append(SequenceEvenements(int(u), comps, np.array(corr, dtype=np.int64), idx))
    return seqs


def _entrees(seq: SequenceEvenements, V: int) -> torch.Tensor:
    """Matrice (E, 2V) : la ligne e décrit l'événement e-1 (décalage d'un pas)."""
    E = len(seq.competences)
    X = torch.zeros(E, 2 * V)
    for e in range(1, E):
        k = seq.competences[e - 1]
        X[e, k + V * int(seq.correct[e - 1])] += 1.0 / len(k)
    return X


class DKT(nn.Module):
    def __init__(self, V: int, cache: int = 64, dropout: float = 0.2):
        super().__init__()
        self.V = V
        self.gru = nn.GRU(2 * V, cache, batch_first=True)
        self.drop = nn.Dropout(dropout)
        self.sortie = nn.Linear(cache, V)

    def forward(self, X: torch.Tensor) -> torch.Tensor:
        """X : (B, E, 2V) -> logits (B, E, V). Chaque séquence part d'un état nul (réinitialisation)."""
        h, _ = self.gru(X)
        return self.sortie(self.drop(h))


def _lot(seqs: list[SequenceEvenements], V: int):
    """Remplissage à droite + masque. Le remplissage n'influence pas les pas réels (GRU unidirectionnel)."""
    E = max(len(s.competences) for s in seqs)
    X = torch.zeros(len(seqs), E, 2 * V)
    for i, s in enumerate(seqs):
        X[i, : len(s.competences)] = _entrees(s, V)
    return X


def _cibles(seqs, debut=0):
    """Liste (i_seq, e, k, y) pour chaque ligne."""
    b, e_, k_, y_ = [], [], [], []
    for i, s in enumerate(seqs):
        for e, ks in enumerate(s.competences):
            for k in ks:
                b.append(i); e_.append(e); k_.append(int(k)); y_.append(float(s.correct[e]))
    return torch.tensor(b), torch.tensor(e_), torch.tensor(k_), torch.tensor(y_)


def decouper(seqs: list[SequenceEvenements], longueur: int) -> list[SequenceEvenements]:
    """Fenêtres d'entraînement de `longueur` événements (l'état repart de zéro à chaque fenêtre)."""
    res = []
    for s in seqs:
        for a in range(0, len(s.competences), longueur):
            res.append(SequenceEvenements(s.user_id, s.competences[a:a + longueur], s.correct[a:a + longueur],
                                          s.index_lignes[a:a + longueur]))
    return res


@torch.no_grad()
def predire(model: DKT, seqs: list[SequenceEvenements], n_lignes_total: int | None = None,
            taille_lot: int = 32) -> dict[int, float]:
    """Probabilités par index de ligne d'origine. Séquences complètes, sans découpage."""
    model.eval()
    out: dict[int, float] = {}
    ordre = sorted(range(len(seqs)), key=lambda i: len(seqs[i].competences))
    for a in range(0, len(ordre), taille_lot):
        lot = [seqs[i] for i in ordre[a:a + taille_lot]]
        P = torch.sigmoid(model(_lot(lot, model.V)))
        for i, s in enumerate(lot):
            for e, (ks, ix) in enumerate(zip(s.competences, s.index_lignes)):
                for k, j in zip(ks, ix):
                    out[int(j)] = float(P[i, e, int(k)])
    return out


def entrainer(train: list[SequenceEvenements], val: list[SequenceEvenements], V: int, val_df: pd.DataFrame,
              cache=64, dropout=0.2, lr=1e-3, epoques_max=15, patience=3, longueur=200, taille_lot=32,
              graine=42, journal=None):
    """Arrêt précoce sur la log-loss de VALIDATION. Retourne le meilleur modèle et l'historique."""
    from pfa08.evaluation.metrics import evaluer
    torch.manual_seed(graine)
    rng = np.random.default_rng(graine)
    model = DKT(V, cache, dropout)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    perte = nn.BCEWithLogitsLoss()
    fen = decouper(train, longueur)
    meilleur, meilleur_ll, sans_gain, hist = None, math.inf, 0, []
    for ep in range(1, epoques_max + 1):
        model.train()
        ordre = rng.permutation(len(fen))
        total, n_lignes = 0.0, 0
        for a in range(0, len(ordre), taille_lot):
            lot = [fen[i] for i in ordre[a:a + taille_lot]]
            logits = model(_lot(lot, V))
            b, e, k, y = _cibles(lot)
            l = perte(logits[b, e, k], y)
            opt.zero_grad(); l.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            total += float(l.detach()) * len(y)
            n_lignes += len(y)
        p = predire(model, val)
        pv = val_df.index.map(p).to_numpy(dtype=float)
        m = evaluer(val_df["correct"], pv)
        hist.append({"epoque": ep, "perte_train": round(total / n_lignes, 4), **{f"val_{k}": v for k, v in m.items() if k != "n"}})
        if journal:
            journal(hist[-1])
        if m["log_loss"] < meilleur_ll - 1e-4:
            meilleur_ll, meilleur, sans_gain = m["log_loss"], copy.deepcopy(model.state_dict()), 0
        else:
            sans_gain += 1
            if sans_gain >= patience:
                break
    model.load_state_dict(meilleur)
    return model, hist
