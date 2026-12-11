"""S4 — Sensibilité (b) : commandes multi-compétences exclues de l'ENTRAÎNEMENT, des HISTORIQUES et du test.

Hyperparamètres figés sur ceux retenus par la comparaison principale (aucune nouvelle sélection) :
K0a lissage 20 ; K0b C retenu en S3 ; BKT borne G/S retenue en S3 ; DKT configuration retenue en S4.
Prérequis : python backend/scripts/run_dkt.py --sous-ensemble mono
Usage : python backend/scripts/run_sensibilite_mono.py      Sortie : reports/s4/sensibilite_b_mono.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.data.assistments import ajouter_opportunite  # noqa: E402
from pfa08.evaluation.bootstrap import bootstrap_apparie  # noqa: E402
from pfa08.evaluation.metrics import evaluer  # noqa: E402
from pfa08.knowledge_tracing.baselines import RegLogCausale, TauxParCompetence  # noqa: E402
from pfa08.knowledge_tracing.bkt import BKT  # noqa: E402

cfg = yaml.safe_load((RACINE_BACKEND / "configs/kt.yaml").read_text(encoding="utf-8"))
s3 = json.loads((RACINE_PROJET / "reports/resultats_s3.json").read_text(encoding="utf-8"))["journal"]
C_k0b, gs = s3["k0b"]["C_retenu"], s3["bkt"]["g_s_max_retenu"]

df = pd.read_csv(RACINE_PROJET / "data/processed/interactions.csv")
taille = df.groupby(["user_id", "order_id"])["skill_id"].transform("size")
df = ajouter_opportunite(df[taille == 1].reset_index(drop=True))     # opportunités recalculées sans le multi
parts = {k: set(pd.read_csv(RACINE_PROJET / f"data/splits/{k}_users.csv")["user_id"]) for k in ("train", "val", "test")}
D = {k: df[df["user_id"].isin(v)].copy() for k, v in parts.items()}


def sequences(d):
    seqs, idx = {}, {}
    for (u, k), g in d.groupby(["user_id", "skill_id"], sort=False):
        seqs.setdefault(k, []).append(g["correct"].to_numpy()); idx.setdefault(k, []).append(g.index.to_numpy())
    return seqs, idx


T = D["test"]
T["p_k0a"] = TauxParCompetence(cfg["k0a"]["lissage"]).fit(D["train"]).predict_proba(T)
T["p_k0b"] = RegLogCausale(C_k0b).fit(D["train"]).predict_proba(T)
bkt = BKT(g_max=gs, s_max=gs, min_sequences=cfg["bkt"]["min_sequences"], inits=[tuple(i) for i in cfg["bkt"]["inits"]])
bkt.fit(sequences(D["train"])[0])
seqs, idx = sequences(T)
p = pd.Series(np.nan, index=T.index)
for k, preds in bkt.predire(seqs).items():
    for ix, pr in zip(idx[k], preds):
        p.loc[ix] = pr
T["p_bkt"] = p
dkt = pd.read_csv(RACINE_PROJET / "reports/dkt/predictions_test_dkt_mono.csv")
T = T.merge(dkt[["user_id", "order_id", "skill_id", "p_dkt"]], on=["user_id", "order_id", "skill_id"], validate="one_to_one")
assert len(T) == len(D["test"]) and not T.filter(like="p_").isna().any().any()

res = {"description": "multi-compétences exclues de l'entraînement, des historiques et du test ; hyperparamètres figés",
       "hyperparametres": {"k0b_C": C_k0b, "bkt_g_s_max": gs,
                           "dkt": json.loads((RACINE_PROJET / "reports/dkt/selection_dkt_mono.json").read_text())["retenu"]},
       "effectifs": {k: {"lignes": int(len(d)), "apprenants": int(d.user_id.nunique())} for k, d in D.items()},
       "test": {m: evaluer(T["correct"], T[c]) for m, c in
                {"K0a": "p_k0a", "K0b": "p_k0b", "BKT": "p_bkt", "DKT": "p_dkt"}.items()}}
T.to_csv(RACINE_PROJET / "reports/s4/predictions_test_mono_b.csv", index=False)

# bootstrap apparié par apprenant (1 000 tirages)
MODELES = {"K0a": "p_k0a", "K0b": "p_k0b", "BKT": "p_bkt", "DKT": "p_dkt"}
bs = bootstrap_apparie(T, MODELES, [("BKT", "K0b"), ("DKT", "K0b"), ("DKT", "BKT")], B=1000, graine=42)
res["bootstrap"] = {k: v for k, v in bs.items() if k.startswith("delta") or k == "parametres"}
(RACINE_PROJET / "reports/s4/sensibilite_b_mono.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(res, indent=2, ensure_ascii=False))
