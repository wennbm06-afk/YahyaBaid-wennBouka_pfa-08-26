"""S4 — Entraînement et sélection de DKT (K2) sur la partition figée en S2.

Le test n'intervient qu'une fois, après la sélection, pour produire les prédictions finales.
Usage : python backend/scripts/run_dkt.py [--sous-ensemble mono]
  --sous-ensemble mono : sensibilité (b), commandes multi-compétences exclues partout,
                         configuration DKT retenue sur la grille principale (pas de nouvelle grille).
Sorties : reports/dkt/*.json, reports/dkt/predictions_test_dkt[_mono].csv
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.evaluation.metrics import evaluer  # noqa: E402
from pfa08.knowledge_tracing.dkt import Vocabulaire, construire_sequences, entrainer, predire  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--sous-ensemble", choices=["principal", "mono"], default="principal")
args = ap.parse_args()

cfg = yaml.safe_load((RACINE_BACKEND / "configs/dkt.yaml").read_text(encoding="utf-8"))
torch.manual_seed(cfg["graine"]); np.random.seed(cfg["graine"])
torch.use_deterministic_algorithms(True)
out = RACINE_PROJET / "reports/dkt"
out.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RACINE_PROJET / "data/processed/interactions.csv").sort_values(cfg["ordre_evenements"], kind="mergesort").reset_index(drop=True)
if args.sous_ensemble == "mono":
    n = df.groupby(["user_id", "order_id"])["skill_id"].transform("size")
    df = df[n == 1].reset_index(drop=True)
parts = {k: set(pd.read_csv(RACINE_PROJET / f"data/splits/{k}_users.csv")["user_id"]) for k in ("train", "val", "test")}
D = {k: df[df["user_id"].isin(v)] for k, v in parts.items()}

vocab = Vocabulaire(cfg["vocabulaire"]["min_apprenants"]).fit(D["train"])
S = {k: construire_sequences(d, vocab) for k, d in D.items()}
e = cfg["entrainement"]
print(f"[{args.sous_ensemble}] vocabulaire {vocab.taille} (dont INCONNUE), séquences "
      + ", ".join(f"{k}={len(v)}" for k, v in S.items()), flush=True)

if args.sous_ensemble == "principal":
    grille = [(c, lr) for c in cfg["grille_validation"]["cache"] for lr in cfg["grille_validation"]["lr"]]
else:
    choix = json.loads((out / "selection_dkt.json").read_text(encoding="utf-8"))["retenu"]
    grille = [(choix["cache"], choix["lr"])]

resultats, modeles = [], {}
for cache, lr in grille:
    t0 = time.time()
    m, hist = entrainer(S["train"], S["val"], vocab.taille, D["val"], cache=cache, dropout=e["dropout"], lr=lr,
                        epoques_max=e["epoques_max"], patience=e["patience"], longueur=e["longueur_fenetre"],
                        taille_lot=e["taille_lot"], graine=cfg["graine"])
    pv = D["val"].index.map(predire(m, S["val"])).to_numpy(dtype=float)
    r = {"cache": cache, "lr": lr, "epoques": len(hist), "duree_s": round(time.time() - t0, 1),
         **evaluer(D["val"]["correct"], pv), "historique": hist}
    resultats.append(r); modeles[(cache, lr)] = m
    print({k: v for k, v in r.items() if k != "historique"}, flush=True)

best = min(resultats, key=lambda r: r["log_loss"])
model = modeles[(best["cache"], best["lr"])]
suffixe = "" if args.sous_ensemble == "principal" else "_mono"
torch.save(model.state_dict(), out / f"dkt{suffixe}.pt")

# ---- Test : une seule évaluation, après la sélection
pt = predire(model, S["test"])
T = D["test"].copy()
T["p_dkt"] = T.index.map(pt).to_numpy(dtype=float)
assert T["p_dkt"].notna().all()
T[["user_id", "order_id", "skill_id", "correct", "p_dkt"]].to_csv(out / f"predictions_test_dkt{suffixe}.csv", index=False)

sel = {"sous_ensemble": args.sous_ensemble, "critere": "log_loss validation",
       "retenu": {k: best[k] for k in ("cache", "lr", "epoques")},
       "grille": [{k: v for k, v in r.items() if k != "historique"} for r in resultats],
       "historique_retenu": best["historique"],
       "vocabulaire": vocab.taille, "test": evaluer(T["correct"], T["p_dkt"]),
       "n_parametres": int(sum(p.numel() for p in model.parameters())),
       "torch": torch.__version__}
(out / f"selection_dkt{suffixe}.json").write_text(json.dumps(sel, indent=2, ensure_ascii=False), encoding="utf-8")
print("retenu", sel["retenu"], "test", sel["test"])
