"""Métriques de prédiction : AUC, log-loss, Brier, erreur de calibration (ECE), analyse par longueur d'historique."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score

TRANCHES = [(1, 1, "1"), (2, 5, "2-5"), (6, 10, "6-10"), (11, 20, "11-20"), (21, 10**9, ">20")]


def ece(y, p, n_bins=10) -> float:
    y, p = np.asarray(y), np.asarray(p)
    bins = np.minimum((p * n_bins).astype(int), n_bins - 1)
    total = 0.0
    for b in range(n_bins):
        m = bins == b
        if m.any():
            total += m.mean() * abs(y[m].mean() - p[m].mean())
    return float(total)


def courbe_fiabilite(y, p, n_bins=10) -> pd.DataFrame:
    y, p = np.asarray(y), np.asarray(p)
    bins = np.minimum((p * n_bins).astype(int), n_bins - 1)
    df = pd.DataFrame({"bin": bins, "y": y, "p": p}).groupby("bin").agg(p_moy=("p", "mean"), y_obs=("y", "mean"), n=("y", "size"))
    return df.reset_index()


def evaluer(y, p) -> dict:
    y = np.asarray(y)
    p = np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6)
    return {
        "n": int(len(y)),
        "auc": round(float(roc_auc_score(y, p)), 4),
        "log_loss": round(float(log_loss(y, p)), 4),
        "brier": round(float(brier_score_loss(y, p)), 4),
        "ece": round(ece(y, p), 4),
    }


def evaluer_par_tranche(df: pd.DataFrame, col_p: str) -> pd.DataFrame:
    """df doit contenir 'correct', 'opportunite' et la colonne de prédiction."""
    lignes = []
    for a, b, nom in TRANCHES:
        sous = df[(df["opportunite"] >= a) & (df["opportunite"] <= b)]
        if len(sous) and sous["correct"].nunique() == 2:
            lignes.append({"tranche_opportunite": nom, **evaluer(sous["correct"], sous[col_p])})
    return pd.DataFrame(lignes)
