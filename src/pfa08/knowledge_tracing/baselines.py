"""Références K0 pour la comparaison avec BKT et DKT.

K0a — statique : taux de réussite de la compétence sur l'ensemble d'entraînement (lissé vers la moyenne globale).
       Ne regarde pas l'historique de l'apprenant.
K0b — régression logistique causale : compétence (one-hot) + nombres de succès et d'échecs ANTÉRIEURS
       de l'apprenant sur cette compétence (type Performance Factors Analysis). Les compteurs sont
       décalés d'un pas : la réponse C_t n'entre jamais dans les variables qui prédisent C_t.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OneHotEncoder


class TauxParCompetence:
    def __init__(self, lissage: float = 20.0):
        self.lissage = lissage

    def fit(self, df: pd.DataFrame):
        self.global_ = df["correct"].mean()
        g = df.groupby("skill_id")["correct"].agg(["sum", "size"])
        self.taux_ = ((g["sum"] + self.lissage * self.global_) / (g["size"] + self.lissage)).to_dict()
        return self

    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        return df["skill_id"].map(self.taux_).fillna(self.global_).to_numpy()


def compteurs_causaux(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute succes_avant / echecs_avant (strictement antérieurs) par (apprenant, compétence).
    df doit être trié chronologiquement par apprenant."""
    d = df.copy()
    grp = d.groupby(["user_id", "skill_id"])["correct"]
    d["succes_avant"] = grp.cumsum() - d["correct"]
    d["echecs_avant"] = grp.cumcount() - d["succes_avant"]
    return d


class RegLogCausale:
    def __init__(self, C: float = 1.0):
        self.C = C

    def _X(self, d, fit=False):
        oh = self.enc_.fit_transform(d[["skill_id"]]) if fit else self.enc_.transform(d[["skill_id"]])
        num = np.column_stack([np.log1p(d["succes_avant"]), np.log1p(d["echecs_avant"])])
        return sparse.hstack([oh, sparse.csr_matrix(num)]).tocsr()

    def fit(self, df: pd.DataFrame):
        self.enc_ = OneHotEncoder(handle_unknown="ignore")
        d = compteurs_causaux(df)
        self.model_ = LogisticRegression(C=self.C, max_iter=2000).fit(self._X(d, fit=True), d["correct"])
        return self

    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        return self.model_.predict_proba(self._X(compteurs_causaux(df)))[:, 1]
