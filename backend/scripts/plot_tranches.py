"""Figure : AUC et log-loss par longueur d'historique (test). Usage : python backend/scripts/plot_tranches.py"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_PROJET  # noqa: E402
t = pd.read_csv(RACINE_PROJET / "reports/bkt/test_par_tranche.csv")
ordre = ["1", "2-5", "6-10", "11-20", ">20"]
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
for nom, g in t.groupby("modele"):
    g = g.set_index("tranche_opportunite").loc[ordre]
    axes[0].plot(ordre, g["auc"], marker="o", label=nom)
    axes[1].plot(ordre, g["log_loss"], marker="o", label=nom)
axes[0].set_title("AUC (plus haut = mieux)"); axes[1].set_title("Log-loss (plus bas = mieux)")
for a in axes:
    a.set_xlabel("rang de l'opportunité dans la séquence (apprenant, compétence)"); a.grid(alpha=.3)
axes[0].legend()
fig.suptitle("Ensemble de test — performance selon la longueur d'historique")
fig.tight_layout(); fig.savefig(RACINE_PROJET / "reports/figures/test_par_tranche.png", dpi=150)
