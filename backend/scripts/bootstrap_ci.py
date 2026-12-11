"""Intervalles de confiance à 95 % par bootstrap sur les APPRENANTS du test (les interactions d'un
même apprenant ne sont pas indépendantes : on rééchantillonne des apprenants entiers).

Usage : python backend/scripts/bootstrap_ci.py  (après run_kt_experiments.py)
Sortie : reports/bkt/bootstrap_ic95.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import log_loss, roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_PROJET  # noqa: E402
df = pd.read_csv(RACINE_PROJET / "reports/bkt/predictions_test.csv")
cols = {"K0a": "p_k0a", "K0b": "p_k0b", "BKT": "p_bkt"}
users = df["user_id"].unique()
groupes = {u: g.index.to_numpy() for u, g in df.groupby("user_id")}
rng = np.random.default_rng(42)
B = 300
tirages = {f"auc_{m}": [] for m in cols} | {f"logloss_{m}": [] for m in cols} | {"diff_auc_BKT_K0b": [], "diff_logloss_BKT_K0b": []}
for _ in range(B):
    idx = np.concatenate([groupes[u] for u in rng.choice(users, size=len(users), replace=True)])
    s = df.loc[idx]
    y = s["correct"].to_numpy()
    for m, c in cols.items():
        tirages[f"auc_{m}"].append(roc_auc_score(y, s[c]))
        tirages[f"logloss_{m}"].append(log_loss(y, np.clip(s[c], 1e-6, 1 - 1e-6)))
    tirages["diff_auc_BKT_K0b"].append(tirages["auc_BKT"][-1] - tirages["auc_K0b"][-1])
    tirages["diff_logloss_BKT_K0b"].append(tirages["logloss_BKT"][-1] - tirages["logloss_K0b"][-1])
res = {k: {"moyenne": round(float(np.mean(v)), 4), "ic95": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]}
       for k, v in tirages.items()}
res["parametres"] = {"B": B, "graine": 42, "unite": "apprenant", "n_apprenants_test": int(len(users))}
(RACINE_PROJET / "reports/bkt/bootstrap_ic95.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
print(json.dumps(res, indent=2))
