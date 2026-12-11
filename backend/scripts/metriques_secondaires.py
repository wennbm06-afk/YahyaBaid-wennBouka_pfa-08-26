"""S5 — Métriques secondaires par commande et par apprenant (recommandation R6), à titre DESCRIPTIF.

Le critère principal reste inchangé (lignes commande x compétence, chacune de poids 1 ; rapport n° 4).
Le test est déjà consulté : ces chiffres ne servent à aucune décision.
  par commande  : une commande = une observation ; probabilité = moyenne des probabilités de ses lignes ;
  par apprenant : métrique calculée pour chaque apprenant puis moyennée (chaque apprenant pèse 1) ;
                  l'AUC n'est définie que pour les apprenants ayant au moins une réussite et un échec.
IC 95 % par bootstrap sur les apprenants (2 000 tirages, graine 42).
Usage : python backend/scripts/metriques_secondaires.py     Sortie : reports/s5/metriques_secondaires.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import log_loss, roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_PROJET  # noqa: E402
from pfa08.evaluation.bootstrap import bootstrap_apparie  # noqa: E402
from pfa08.evaluation.metrics import evaluer  # noqa: E402

MODELES = {"K0a": "p_k0a", "K0b": "p_k0b", "BKT": "p_bkt", "DKT": "p_dkt"}
cle = ["user_id", "order_id", "skill_id"]
df = pd.read_csv(RACINE_PROJET / "reports/bkt/predictions_test.csv").merge(
    pd.read_csv(RACINE_PROJET / "reports/dkt/predictions_test_dkt.csv")[cle + ["p_dkt"]], on=cle, validate="one_to_one")

# --- par commande
cmd = df.groupby(["user_id", "order_id"]).agg(correct=("correct", "first"), **{c: (c, "mean") for c in MODELES.values()}).reset_index()
par_commande = {m: evaluer(cmd["correct"], cmd[c]) for m, c in MODELES.items()}
bs_cmd = bootstrap_apparie(cmd, MODELES, [("DKT", "K0b"), ("BKT", "K0b")], B=2000, graine=42)


# --- par apprenant (macro)
def par_apprenant(d):
    lignes = []
    for u, g in d.groupby("user_id"):
        y = g["correct"].to_numpy()
        r = {"user_id": u, "n": len(g)}
        for m, c in MODELES.items():
            p = np.clip(g[c].to_numpy(), 1e-6, 1 - 1e-6)
            r[f"ll_{m}"] = log_loss(y, p, labels=[0, 1])
            r[f"auc_{m}"] = roc_auc_score(y, p) if 0 < y.sum() < len(y) else np.nan
        lignes.append(r)
    return pd.DataFrame(lignes)


A = par_apprenant(df)
rng = np.random.default_rng(42)
macro = {}
for met in ("auc", "ll"):
    for m in MODELES:
        macro[f"{met}_{m}"] = round(float(A[f"{met}_{m}"].mean()), 4)
    for a, b in [("DKT", "K0b"), ("BKT", "K0b")]:
        d = (A[f"{met}_{a}"] - A[f"{met}_{b}"]).dropna().to_numpy()
        bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
        macro[f"delta_{met}_{a}-{b}"] = {"direct": round(float(d.mean()), 4),
                                          "ic95": [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)],
                                          "part_apprenants_favorables": round(float((d > 0).mean() if met == "auc" else (d < 0).mean()), 3),
                                          "apprenants": int(len(d))}
res = {"statut": "descriptif ; critère principal inchangé ; test déjà consulté",
       "par_commande": {"commandes": int(len(cmd)), "metriques": par_commande,
                        "contrastes": {k: v for k, v in bs_cmd.items() if k.startswith("delta")}},
       "par_apprenant": {"apprenants": int(len(A)), "apprenants_avec_auc_definie": int(A["auc_K0b"].notna().sum()),
                         "macro": macro}}
(RACINE_PROJET / "reports/s5/metriques_secondaires.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(res, indent=2, ensure_ascii=False))
