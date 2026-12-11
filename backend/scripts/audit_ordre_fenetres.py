"""S5 — Audit de l'ordre des événements et des fenêtres de 200 événements (recommandation R5).

Toutes les analyses de ce script utilisent la VALIDATION (le test est déjà consulté, protocole S5 §1).
  ordre     : concordance de l'ordre par order_id avec le compteur opportunity_original d'ASSISTments,
              ex aequo, rang recalculé ;
  fenetres  : (a) même modèle DKT (graine 42, entraîné sur fenêtres de 200), évalué sur séquences entières
              ou avec réinitialisation de l'état tous les 200 événements ;
              (b) réentraînement avec fenêtres de 100 et 400 (et 200 déjà disponible), mêmes autres réglages.
Usage : python -u backend/scripts/audit_ordre_fenetres.py ordre | evaluation | entrainer <longueur> | resume
Sortie : reports/s5/audit_ordre.json, reports/s5/fenetres/*.json, reports/s5/fenetres.json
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
from pfa08.data.assistments import charger_brut  # noqa: E402
from pfa08.evaluation.metrics import evaluer  # noqa: E402
from pfa08.knowledge_tracing.dkt import DKT, Vocabulaire, construire_sequences, decouper, entrainer, predire  # noqa: E402

OUT = RACINE_PROJET / "reports/s5"
(OUT / "fenetres").mkdir(parents=True, exist_ok=True)
action = sys.argv[1]


def donnees():
    cfg = yaml.safe_load((RACINE_BACKEND / "configs/dkt.yaml").read_text(encoding="utf-8"))
    df = pd.read_csv(RACINE_PROJET / "data/processed/interactions.csv").sort_values(cfg["ordre_evenements"], kind="mergesort").reset_index(drop=True)
    parts = {k: set(pd.read_csv(RACINE_PROJET / f"data/splits/{k}_users.csv")["user_id"]) for k in ("train", "val")}
    D = {k: df[df["user_id"].isin(v)] for k, v in parts.items()}
    vocab = Vocabulaire(cfg["vocabulaire"]["min_apprenants"]).fit(D["train"])
    return cfg, D, vocab, {k: construire_sequences(d, vocab) for k, d in D.items()}


if action == "ordre":
    cfg = yaml.safe_load((RACINE_BACKEND / "configs/data.yaml").read_text(encoding="utf-8"))
    b = charger_brut(RACINE_PROJET / cfg["corpus"]["fichier"], cfg["corpus"]["encodage"])
    d = b.dropna(subset=["skill_id"])
    d = d[d["original"] == 1].drop_duplicates(["order_id", "skill_id"]).copy()
    d = d.sort_values(["user_id", "order_id"], kind="mergesort")
    g = d.groupby(["user_id", "skill_id"])["opportunity_original"]
    strict = g.apply(lambda s: bool(s.diff().dropna().gt(0).all()))
    d["rang"] = d.groupby(["user_id", "skill_id"]).cumcount() + 1
    taille = d.groupby(["user_id", "order_id"])["skill_id"].transform("size")
    res = {
        "lignes": int(len(d)), "sequences_apprenant_competence": int(len(strict)),
        "part_sequences_opportunity_strictement_croissante": round(float(strict.mean()), 6),
        "sequences_discordantes": int((~strict).sum()),
        "part_lignes_rang_egal_opportunity": round(float((d["rang"] == d["opportunity_original"]).mean()), 4),
        "ex_aequo_user_order": int(d.duplicated(["user_id", "order_id"]).sum()),
        "ex_aequo_user_order_lignes_multi_competences": int((d.duplicated(["user_id", "order_id"]) & (taille > 1)).sum()),
        "ex_aequo_user_order_skill": int(d.duplicated(["user_id", "order_id", "skill_id"]).sum()),
        "order_id_partages_entre_apprenants": int((d.groupby("order_id")["user_id"].nunique() > 1).sum()),
        "lecture": "order_id et le compteur d'ASSISTments donnent le même ordre dans chaque séquence ; le rang recalculé "
                   "diffère du compteur quand des opportunités ont été retirées au nettoyage (sauts du compteur), sans "
                   "changer l'ordre.",
    }
    (OUT / "audit_ordre.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=2, ensure_ascii=False))

elif action == "evaluation":
    cfg, D, vocab, S = donnees()
    sel = json.loads((RACINE_PROJET / "reports/dkt/selection_dkt.json").read_text())["retenu"]
    m = DKT(vocab.taille, sel["cache"], cfg["entrainement"]["dropout"])
    m.load_state_dict(torch.load(RACINE_PROJET / "reports/dkt/dkt.pt"))
    res = {}
    for nom, seqs in [("sequences_entieres", S["val"]), ("reinitialisation_tous_les_200", decouper(S["val"], 200))]:
        p = D["val"].index.map(predire(m, seqs)).to_numpy(dtype=float)
        res[nom] = evaluer(D["val"]["correct"], p)
    longueurs = pd.Series([len(s.competences) for s in S["val"]])
    res["apprenants_validation_au_dela_de_200_evenements"] = int((longueurs > 200).sum())
    res["part_evenements_validation_au_dela_du_200e"] = round(float((longueurs - 200).clip(lower=0).sum() / longueurs.sum()), 4)
    (OUT / "fenetres" / "evaluation_modele_200.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))

elif action == "entrainer":
    L = int(sys.argv[2])
    cfg, D, vocab, S = donnees()
    sel = json.loads((RACINE_PROJET / "reports/dkt/selection_dkt.json").read_text())["retenu"]
    torch.use_deterministic_algorithms(True)
    e, t0 = cfg["entrainement"], time.time()
    m, hist = entrainer(S["train"], S["val"], vocab.taille, D["val"], cache=sel["cache"], dropout=e["dropout"], lr=sel["lr"],
                        epoques_max=e["epoques_max"], patience=e["patience"], longueur=L, taille_lot=e["taille_lot"], graine=cfg["graine"])
    res = {"longueur_fenetre": L, "epoques": len(hist), "duree_s": round(time.time() - t0, 1)}
    for nom, seqs in [("sequences_entieres", S["val"]), (f"reinitialisation_tous_les_{L}", decouper(S["val"], L))]:
        p = D["val"].index.map(predire(m, seqs)).to_numpy(dtype=float)
        res[nom] = evaluer(D["val"]["correct"], p)
    (OUT / "fenetres" / f"entrainement_{L}.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))

elif action == "resume":
    sel = json.loads((RACINE_PROJET / "reports/dkt/selection_dkt.json").read_text())
    ev = json.loads((OUT / "fenetres/evaluation_modele_200.json").read_text())
    lignes = [{"longueur_fenetre": 200, "val_seq_entieres_auc": ev["sequences_entieres"]["auc"],
               "val_seq_entieres_ll": ev["sequences_entieres"]["log_loss"],
               "val_reinit_auc": ev["reinitialisation_tous_les_200"]["auc"],
               "val_reinit_ll": ev["reinitialisation_tous_les_200"]["log_loss"], "epoques": sel["retenu"]["epoques"]}]
    for f in sorted((OUT / "fenetres").glob("entrainement_*.json")):
        r = json.loads(f.read_text())
        L = r["longueur_fenetre"]
        lignes.append({"longueur_fenetre": L, "val_seq_entieres_auc": r["sequences_entieres"]["auc"],
                       "val_seq_entieres_ll": r["sequences_entieres"]["log_loss"],
                       "val_reinit_auc": r[f"reinitialisation_tous_les_{L}"]["auc"],
                       "val_reinit_ll": r[f"reinitialisation_tous_les_{L}"]["log_loss"], "epoques": r["epoques"]})
    t = pd.DataFrame(lignes).sort_values("longueur_fenetre")
    (OUT / "fenetres.json").write_text(json.dumps({"tableau": t.to_dict(orient="records"),
                                                   "longueurs_validation": {k: ev[k] for k in ev if k.startswith(("apprenants", "part"))}},
                                                  indent=2, ensure_ascii=False), encoding="utf-8")
    print(t.to_string(index=False))
