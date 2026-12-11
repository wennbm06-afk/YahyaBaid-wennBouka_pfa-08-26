"""Bootstrap apparié par apprenant.

Les interactions d'un même apprenant ne sont pas indépendantes : on rééchantillonne des apprenants
entiers, avec remise. Les mêmes tirages servent à tous les modèles, ce qui rend les contrastes appariés.
On distingue toujours :
  * `direct`             : la métrique (ou l'écart) calculée une fois sur l'ensemble de test ;
  * `moyenne_bootstrap`  : la moyenne des B réplications ;
  * `ic95`               : percentiles 2,5 % et 97,5 % des B réplications.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import log_loss, roc_auc_score


def _ll(y, p):
    return log_loss(y, np.clip(p, 1e-6, 1 - 1e-6), labels=[0, 1])


def bootstrap_apparie(d: pd.DataFrame, modeles: dict[str, str], contrastes: list[tuple[str, str]],
                      B: int = 2000, graine: int = 42) -> dict:
    d = d.reset_index(drop=True)
    u = d["user_id"].to_numpy()
    users = np.unique(u)
    pos = {x: np.flatnonzero(u == x) for x in users}
    y = d["correct"].to_numpy()
    P = {m: d[c].to_numpy(dtype=float) for m, c in modeles.items()}
    rng = np.random.default_rng(graine)
    tir = {(met, m): np.empty(B) for met in ("auc", "ll") for m in modeles}
    for b in range(B):
        idx = np.concatenate([pos[x] for x in rng.choice(users, size=len(users), replace=True)])
        yy = y[idx]
        for m in modeles:
            tir[("auc", m)][b] = roc_auc_score(yy, P[m][idx])
            tir[("ll", m)][b] = _ll(yy, P[m][idx])
    direct = {("auc", m): roc_auc_score(y, P[m]) for m in modeles} | {("ll", m): _ll(y, P[m]) for m in modeles}

    def r(x):
        return round(float(x), 5)

    res = {}
    for met in ("auc", "ll"):
        for m in modeles:
            v = tir[(met, m)]
            res[f"{met}_{m}"] = {"direct": r(direct[(met, m)]), "moyenne_bootstrap": r(v.mean()),
                                 "ic95": [r(np.percentile(v, 2.5)), r(np.percentile(v, 97.5))]}
        for a, c in contrastes:
            v = tir[(met, a)] - tir[(met, c)]
            fav = (v > 0) if met == "auc" else (v < 0)
            res[f"delta_{met}_{a}-{c}"] = {"direct": r(direct[(met, a)] - direct[(met, c)]),
                                           "moyenne_bootstrap": r(v.mean()), "ecart_type_bootstrap": r(v.std(ddof=1)),
                                           "ic95": [r(np.percentile(v, 2.5)), r(np.percentile(v, 97.5))],
                                           "part_tirages_favorables": r(fav.mean())}
    res["parametres"] = {"B": B, "graine": graine, "apprenants": int(len(users)), "lignes": int(len(d))}
    return res
