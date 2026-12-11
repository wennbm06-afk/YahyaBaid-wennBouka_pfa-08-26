"""S4 — Comparaison K0a / K0b / K1 BKT / K2 DKT sur le test S3 (mêmes 46 544 lignes) + diagnostics.

Répond à l'expertise S2-S3 :
  * estimation directe sur test ET estimation bootstrap distinguées (§3, §5) ;
  * bootstrap apparié par apprenant, 2 000 tirages, sur prédictions non arrondies ;
  * calibration : définition de l'ECE, effectifs et fiabilité par classe de probabilité ;
  * tranches d'historique avec effectifs et IC ;
  * sensibilité (a) : modèles principaux évalués sur les seules cibles mono-compétence.
Convention de pondération : chaque LIGNE (commande x compétence) compte pour 1.

Usage : python backend/scripts/evaluate_s4.py     Sortie : reports/resultats_s4.json, reports/s4/*.csv, figures
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_PROJET  # noqa: E402
from pfa08.evaluation.bootstrap import bootstrap_apparie  # noqa: E402
from pfa08.evaluation.metrics import TRANCHES, courbe_fiabilite, evaluer  # noqa: E402

B_PRINCIPAL, B_SECONDAIRE, GRAINE = 2000, 1000, 42
MODELES = {"K0a": "p_k0a", "K0b": "p_k0b", "BKT": "p_bkt", "DKT": "p_dkt"}
CONTRASTES = [("BKT", "K0b"), ("DKT", "K0b"), ("DKT", "BKT")]
out = RACINE_PROJET / "reports/s4"
out.mkdir(parents=True, exist_ok=True)

s3 = pd.read_csv(RACINE_PROJET / "reports/bkt/predictions_test.csv")
dkt = pd.read_csv(RACINE_PROJET / "reports/dkt/predictions_test_dkt.csv")
cle = ["user_id", "order_id", "skill_id"]
assert not s3.duplicated(cle).any() and not dkt.duplicated(cle).any()
df = s3.merge(dkt[cle + ["p_dkt"]], on=cle, how="inner", validate="one_to_one")
assert len(df) == len(s3) == len(dkt), "les quatre modèles doivent couvrir exactement les mêmes lignes"
df["taille_commande"] = df.groupby(["user_id", "order_id"])["skill_id"].transform("size")


def bootstrap(d, B, contrastes=CONTRASTES):
    return bootstrap_apparie(d, MODELES, contrastes, B=B, graine=GRAINE)


resultat = {"convention": {"ponderation": "chaque ligne (commande x compétence) compte pour 1",
                           "bootstrap": f"apprenants rééchantillonnés avec remise, B = {B_PRINCIPAL}, graine {GRAINE}, "
                                        "IC percentile 2,5-97,5 %, contrastes appariés (mêmes tirages)",
                           "ece": "10 classes de largeur 0,1 sur la probabilité prédite ; "
                                  "ECE = somme_b (n_b / n) x |taux observé_b - probabilité moyenne_b|"},
            "effectifs_test": {"lignes": int(len(df)), "apprenants": int(df.user_id.nunique()),
                               "commandes": int(df.groupby(["user_id", "order_id"]).ngroups),
                               "lignes_mono": int((df.taille_commande == 1).sum()),
                               "lignes_multi": int((df.taille_commande > 1).sum())}}

# 1) Tableau principal
resultat["test"] = {m: evaluer(df["correct"], df[c]) for m, c in MODELES.items()}
print(pd.DataFrame(resultat["test"]).T, flush=True)

# 2) Bootstrap principal (2 000 tirages)
resultat["bootstrap"] = bootstrap(df, B_PRINCIPAL)
for k in [c for c in resultat["bootstrap"] if c.startswith("delta")]:
    print(k, resultat["bootstrap"][k], flush=True)

# 3) Calibration par classe
cal = []
for m, c in MODELES.items():
    t = courbe_fiabilite(df["correct"], df[c])
    t["modele"] = m
    t["classe"] = t["bin"].map(lambda b: f"[{b/10:.1f} ; {(b+1)/10:.1f}[")
    t["ecart"] = (t["y_obs"] - t["p_moy"]).round(4)
    cal.append(t)
cal = pd.concat(cal)[["modele", "classe", "n", "p_moy", "y_obs", "ecart"]].round(4)
cal.to_csv(out / "calibration_par_classe.csv", index=False)
resultat["calibration_par_classe"] = cal.to_dict(orient="records")

# 4) Tranches d'historique : effectifs + AUC avec IC (1 000 tirages)
tr = []
for a, b, nom in TRANCHES:
    d = df[(df["opportunite"] >= a) & (df["opportunite"] <= b)]
    bs = bootstrap(d, B_SECONDAIRE, contrastes=[("DKT", "K0b"), ("BKT", "K0b")])
    ligne = {"tranche": nom, "lignes": int(len(d)), "apprenants": int(d.user_id.nunique()),
             "taux_reussite": round(float(d.correct.mean()), 4)}
    for m in MODELES:
        ligne[f"auc_{m}"] = round(bs[f"auc_{m}"]["direct"], 4)
        ligne[f"ic_auc_{m}"] = [round(x, 4) for x in bs[f"auc_{m}"]["ic95"]]
        ligne[f"ll_{m}"] = round(bs[f"ll_{m}"]["direct"], 4)
    for cst in ("DKT-K0b", "BKT-K0b"):
        ligne[f"delta_auc_{cst}"] = round(bs[f"delta_auc_{cst}"]["direct"], 4)
        ligne[f"ic_delta_auc_{cst}"] = [round(x, 4) for x in bs[f"delta_auc_{cst}"]["ic95"]]
    tr.append(ligne)
    print(nom, len(d), flush=True)
pd.DataFrame(tr).to_csv(out / "tranches_historique.csv", index=False)
resultat["tranches"] = tr

# 5) Sensibilité (a) : cibles mono-compétence, historiques inchangés
mono = df[df["taille_commande"] == 1]
resultat["sensibilite_a_mono_cibles"] = {
    "description": "modèles principaux inchangés ; évaluation restreinte aux lignes dont la commande n'a qu'une compétence",
    "lignes": int(len(mono)), "apprenants": int(mono.user_id.nunique()),
    "test": {m: evaluer(mono["correct"], mono[c]) for m, c in MODELES.items()},
    "bootstrap": {k: v for k, v in bootstrap(mono, B_SECONDAIRE).items() if k.startswith("delta")}}

(RACINE_PROJET / "reports/resultats_s4.json").write_text(json.dumps(resultat, indent=2, ensure_ascii=False), encoding="utf-8")

# Figures
fig, ax = plt.subplots(figsize=(6, 6))
ax.plot([0, 1], [0, 1], "k--", lw=1, label="calibration parfaite")
for m in MODELES:
    t = cal[cal.modele == m]
    ax.plot(t["p_moy"], t["y_obs"], marker="o", label=m)
ax.set_xlabel("probabilité prédite (moyenne de la classe)"); ax.set_ylabel("taux de réussite observé")
ax.set_title("Fiabilité par classe — test S3 (46 544 lignes)"); ax.legend()
fig.tight_layout(); fig.savefig(RACINE_PROJET / "reports/figures/fiabilite_s4.png", dpi=150)

t = pd.DataFrame(tr)
fig, ax = plt.subplots(figsize=(8, 4.5))
x = np.arange(len(t))
for i, m in enumerate(MODELES):
    lo = t[f"auc_{m}"] - t[f"ic_auc_{m}"].map(lambda v: v[0])
    hi = t[f"ic_auc_{m}"].map(lambda v: v[1]) - t[f"auc_{m}"]
    ax.errorbar(x + (i - 1.5) * 0.12, t[f"auc_{m}"], yerr=[lo, hi], fmt="o", capsize=3, label=m)
ax.set_xticks(x, [f"{a}\n(n={n:,})".replace(",", " ") for a, n in zip(t["tranche"], t["lignes"])])
ax.set_xlabel("rang de l'opportunité dans la séquence (apprenant, compétence)"); ax.set_ylabel("AUC (IC 95 %)")
ax.set_title("AUC par longueur d'historique — test S3"); ax.grid(alpha=.3)
ax.set_ylim(0.53, 0.79); ax.legend(ncol=2, loc="lower left")
fig.tight_layout(); fig.savefig(RACINE_PROJET / "reports/figures/tranches_s4.png", dpi=150)
print("ok")
