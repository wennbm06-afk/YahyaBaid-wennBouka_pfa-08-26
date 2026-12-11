"""Clôture S4 (recommandation R3 de l'expertise S4) — DKT répété sur 5 graines.

Configuration FIGÉE (celle retenue en S4 sur validation : cache 128, lr 0,003) ; seule la graine change.
Aucune sélection n'est faite sur le test : les métriques de test par graine sont publiées à titre
descriptif, pour mesurer la dispersion due à l'initialisation et à l'optimisation.
Usage : python -u backend/scripts/run_dkt_graines.py [graine ...]   (sans argument : les 5 graines)
Chaque graine est enregistrée dans reports/dkt/graines/graine_<g>.json (reprise possible) ;
le résumé reports/dkt/graines.json est recalculé à partir des graines terminées.
"""
import json
import sys
import time
from pathlib import Path

import pandas as pd
import torch
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.evaluation.metrics import evaluer  # noqa: E402
from pfa08.knowledge_tracing.dkt import Vocabulaire, construire_sequences, entrainer, predire  # noqa: E402

GRAINES = [42, 7, 123, 2026, 31415]
A_FAIRE = [int(a) for a in sys.argv[1:]] or GRAINES
DOSSIER = RACINE_PROJET / "reports/dkt/graines"
DOSSIER.mkdir(parents=True, exist_ok=True)
cfg = yaml.safe_load((RACINE_BACKEND / "configs/dkt.yaml").read_text(encoding="utf-8"))
retenu = json.loads((RACINE_PROJET / "reports/dkt/selection_dkt.json").read_text(encoding="utf-8"))["retenu"]
torch.use_deterministic_algorithms(True)

df = pd.read_csv(RACINE_PROJET / "data/processed/interactions.csv").sort_values(cfg["ordre_evenements"], kind="mergesort").reset_index(drop=True)
parts = {k: set(pd.read_csv(RACINE_PROJET / f"data/splits/{k}_users.csv")["user_id"]) for k in ("train", "val", "test")}
D = {k: df[df["user_id"].isin(v)] for k, v in parts.items()}
vocab = Vocabulaire(cfg["vocabulaire"]["min_apprenants"]).fit(D["train"])
S = {k: construire_sequences(d, vocab) for k, d in D.items()}
k0b = pd.read_csv(RACINE_PROJET / "reports/bkt/predictions_test.csv")
e = cfg["entrainement"]

for g in A_FAIRE:
    if (DOSSIER / f"graine_{g}.json").exists():
        continue
    t0 = time.time()
    m, hist = entrainer(S["train"], S["val"], vocab.taille, D["val"], cache=retenu["cache"], dropout=e["dropout"],
                        lr=retenu["lr"], epoques_max=e["epoques_max"], patience=e["patience"],
                        longueur=e["longueur_fenetre"], taille_lot=e["taille_lot"], graine=g)
    pv = D["val"].index.map(predire(m, S["val"])).to_numpy(dtype=float)
    T = D["test"].copy()
    T["p_dkt"] = T.index.map(predire(m, S["test"])).to_numpy(dtype=float)
    T = T.merge(k0b[["user_id", "order_id", "skill_id", "p_k0b"]], on=["user_id", "order_id", "skill_id"], validate="one_to_one")
    v, t = evaluer(D["val"]["correct"], pv), evaluer(T["correct"], T["p_dkt"])
    tk = evaluer(T["correct"], T["p_k0b"])
    meilleure = min(hist, key=lambda r: r["val_log_loss"])["epoque"]
    ligne = ({"graine": g, "epoques_executees": len(hist), "meilleure_epoque": meilleure,
                   **{f"val_{k}": v[k] for k in ("auc", "log_loss", "brier", "ece")},
                   **{f"test_{k}": t[k] for k in ("auc", "log_loss", "brier", "ece")},
                   "test_delta_auc_vs_k0b": round(t["auc"] - tk["auc"], 4),
                   "test_delta_ll_vs_k0b": round(t["log_loss"] - tk["log_loss"], 4),
                   "duree_s": round(time.time() - t0, 1)})
    (DOSSIER / f"graine_{g}.json").write_text(json.dumps(ligne, indent=2), encoding="utf-8")
    print(ligne, flush=True)

lignes = [json.loads((DOSSIER / f"graine_{g}.json").read_text()) for g in GRAINES if (DOSSIER / f"graine_{g}.json").exists()]

tab = pd.DataFrame(lignes)
(RACINE_PROJET / "reports/dkt").mkdir(parents=True, exist_ok=True)
tab.to_csv(RACINE_PROJET / "reports/dkt/graines.csv", index=False)
cols = [c for c in tab.columns if c.startswith(("val_", "test_"))]
resume = {c: {"moyenne": round(float(tab[c].mean()), 4), "ecart_type": round(float(tab[c].std(ddof=1)), 4),
              "min": round(float(tab[c].min()), 4), "max": round(float(tab[c].max()), 4)} for c in cols}
sortie = {"configuration_figee": retenu | {"dropout": e["dropout"], "longueur_fenetre": e["longueur_fenetre"]},
          "graines": GRAINES, "regle": "aucune sélection de graine ; test publié à titre descriptif",
          "par_graine": lignes, "resume": resume, "torch": torch.__version__}
(RACINE_PROJET / "reports/dkt/graines.json").write_text(json.dumps(sortie, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(resume, indent=2))
