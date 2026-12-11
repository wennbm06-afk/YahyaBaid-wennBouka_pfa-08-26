"""Expériences S3 : K0a (statique), K0b (régression logistique causale), K1 (BKT).

Mêmes apprenants, mêmes cibles, même partition pour tous les modèles (R6).
Hyperparamètres choisis sur validation ; le test n'est évalué qu'une fois, à la fin.

Usage : python backend/scripts/run_kt_experiments.py
Sorties : reports/k0/*, reports/bkt/*, reports/figures/fiabilite_test.png, reports/resultats_s3.json
"""
import json
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.data.assistments import ajouter_opportunite  # noqa: E402
from pfa08.evaluation.metrics import courbe_fiabilite, evaluer, evaluer_par_tranche  # noqa: E402
from pfa08.knowledge_tracing.baselines import RegLogCausale, TauxParCompetence  # noqa: E402
from pfa08.knowledge_tracing.bkt import BKT  # noqa: E402

cfg = yaml.safe_load((RACINE_BACKEND / "configs/kt.yaml").read_text(encoding="utf-8"))
np.random.seed(cfg["graine"])

df = ajouter_opportunite(pd.read_csv(RACINE_PROJET / "data/processed/interactions.csv"))
parts = {k: set(pd.read_csv(RACINE_PROJET / f"data/splits/{k}_users.csv")["user_id"]) for k in ("train", "val", "test")}
D = {k: df[df["user_id"].isin(v)].copy() for k, v in parts.items()}
assert not (parts["train"] & parts["test"]) and not (parts["train"] & parts["val"]) and not (parts["val"] & parts["test"])


def sequences(d):
    """{skill_id: [array(correct) par apprenant]} + index des lignes pour réaligner les prédictions."""
    seqs, idx = {}, {}
    for (u, k), g in d.groupby(["user_id", "skill_id"], sort=False):
        seqs.setdefault(k, []).append(g["correct"].to_numpy())
        idx.setdefault(k, []).append(g.index.to_numpy())
    return seqs, idx


def predire_bkt(model, d):
    seqs, idx = sequences(d)
    out = pd.Series(np.nan, index=d.index)
    for k, preds in model.predire(seqs).items():
        for ix, p in zip(idx[k], preds):
            out.loc[ix] = p
    return out.to_numpy()


journal = {}
# ---- K0a
t0 = time.time()
k0a = TauxParCompetence(cfg["k0a"]["lissage"]).fit(D["train"])
for k in ("val", "test"):
    D[k]["p_k0a"] = k0a.predict_proba(D[k])
journal["k0a"] = {"val": evaluer(D["val"]["correct"], D["val"]["p_k0a"]), "duree_s": round(time.time() - t0, 1)}

# ---- K0b (C réglé sur validation)
t0 = time.time()
grille = []
for C in cfg["k0b"]["C_grille"]:
    m = RegLogCausale(C).fit(D["train"])
    grille.append({"C": C, **evaluer(D["val"]["correct"], m.predict_proba(D["val"]))})
best_C = min(grille, key=lambda r: r[cfg["selection"]])["C"]
k0b = RegLogCausale(best_C).fit(D["train"])
for k in ("val", "test"):
    D[k]["p_k0b"] = k0b.predict_proba(D[k])
journal["k0b"] = {"grille_validation": grille, "C_retenu": best_C, "duree_s": round(time.time() - t0, 1)}

# ---- K1 BKT (borne G/S réglée sur validation)
t0 = time.time()
seq_train, _ = sequences(D["train"])
grille_bkt, modeles = [], {}
for gs in cfg["bkt"]["grille_g_s_max"]:
    m = BKT(g_max=gs, s_max=gs, min_sequences=cfg["bkt"]["min_sequences"], inits=[tuple(i) for i in cfg["bkt"]["inits"]]).fit(seq_train)
    modeles[gs] = m
    grille_bkt.append({"g_s_max": gs, **evaluer(D["val"]["correct"], predire_bkt(m, D["val"]))})
best_gs = min(grille_bkt, key=lambda r: r[cfg["selection"]])["g_s_max"]
bkt = modeles[best_gs]
for k in ("val", "test"):
    D[k]["p_bkt"] = predire_bkt(bkt, D[k])
journal["bkt"] = {"grille_validation": grille_bkt, "g_s_max_retenu": best_gs,
                  "competences_parametres_propres": len(bkt.params), "duree_s": round(time.time() - t0, 1)}

# ---- Évaluation finale sur TEST (une seule fois)
modeles_cols = {"K0a statique": "p_k0a", "K0b reglog causale": "p_k0b", "K1 BKT": "p_bkt"}
assert not D["test"][list(modeles_cols.values())].isna().any().any()
res = {nom: {"val": evaluer(D["val"]["correct"], D["val"][c]), "test": evaluer(D["test"]["correct"], D["test"][c])}
       for nom, c in modeles_cols.items()}
tranches = pd.concat([evaluer_par_tranche(D["test"], c).assign(modele=nom) for nom, c in modeles_cols.items()])

for d in ("k0", "bkt", "figures"):
    (RACINE_PROJET / "reports" / d).mkdir(parents=True, exist_ok=True)
tranches.to_csv(RACINE_PROJET / "reports/bkt/test_par_tranche.csv", index=False)
(RACINE_PROJET / "reports/bkt/parametres_bkt.json").write_text(json.dumps(bkt.exporter(), indent=2), encoding="utf-8")
pd.DataFrame(grille).to_csv(RACINE_PROJET / "reports/k0/k0b_grille_validation.csv", index=False)
pd.DataFrame(grille_bkt).to_csv(RACINE_PROJET / "reports/bkt/bkt_grille_validation.csv", index=False)
D["test"][["user_id", "skill_id", "order_id", "opportunite", "correct", *modeles_cols.values()]].to_csv(
    RACINE_PROJET / "reports/bkt/predictions_test.csv", index=False)

params = pd.DataFrame(bkt.exporter()["par_competence"]).T
resume_params = params.describe().loc[["mean", "50%", "min", "max"]].round(3).to_dict()

fig, ax = plt.subplots(figsize=(6, 6))
ax.plot([0, 1], [0, 1], "k--", lw=1, label="calibration parfaite")
for nom, c in modeles_cols.items():
    cf = courbe_fiabilite(D["test"]["correct"], D["test"][c])
    ax.plot(cf["p_moy"], cf["y_obs"], marker="o", label=nom)
ax.set_xlabel("probabilité prédite"); ax.set_ylabel("taux de réussite observé")
ax.set_title("Courbe de fiabilité — ensemble de test"); ax.legend()
fig.tight_layout(); fig.savefig(RACINE_PROJET / "reports/figures/fiabilite_test.png", dpi=150)

sortie = {"resultats": res, "journal": journal, "resume_parametres_bkt": resume_params,
          "tranches_test": tranches.to_dict(orient="records")}
(RACINE_PROJET / "reports/resultats_s3.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"resultats": res, "journal": journal, "resume_parametres_bkt": resume_params}, ensure_ascii=False, indent=2))
print(tranches.to_string(index=False))
