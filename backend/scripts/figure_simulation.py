"""Figure S5 : compétences réellement maîtrisées et « fausses maîtrises » après 400 pas (analyse exploratoire)."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_PROJET  # noqa: E402
t = pd.read_csv(RACINE_PROJET / "reports/s5/simulation_400.csv")
t = t[t["mode"] == "livre"]
profils, pols = ["debutant", "intermediaire", "lacunaire"], ["Oracle", "R0", "R1", "R2"]
noms = {"debutant": "Débutant", "intermediaire": "Intermédiaire", "lacunaire": "Lacunaire"}
coul = {"Oracle": "#4d4d4d", "R0": "#9ecae1", "R1": "#4292c6", "R2": "#08519c"}
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
x = np.arange(len(profils))
for ax, col, titre in [(axes[0], "maitrisees_fin", "Compétences réellement maîtrisées (θ ≥ 0,9)"),
                       (axes[1], "faux_maitrises_fin", "« Fausses maîtrises » : BKT ≥ 0,95 mais θ < 0,9")]:
    for i, p in enumerate(pols):
        v = [t[(t.profil == pr) & (t.politique == p)][col].mean() for pr in profils]
        b = ax.bar(x + (i - 1.5) * 0.2, v, 0.2, label=p, color=coul[p])
        ax.bar_label(b, fmt="%.1f", fontsize=7, padding=1)
    ax.set_xticks(x, [noms[p] for p in profils]); ax.set_title(titre, fontsize=10); ax.set_ylim(0, 16.5)
    ax.axhline(15, color="#999", lw=0.8, ls=":"); ax.grid(axis="y", alpha=.3)
axes[0].set_ylabel("sur 15 compétences du noyau (moyenne, 100 apprenants)")
h, l = axes[0].get_legend_handles_labels(); fig.legend(h, l, ncol=4, fontsize=9, loc="lower center", frameon=False)
fig.suptitle("Apprenants simulés, état livré du graphe, 400 pas (analyse exploratoire)", fontsize=11)
fig.tight_layout(rect=(0, 0.07, 1, 1)); fig.savefig(RACINE_PROJET / "reports/figures/simulation_s5.png", dpi=150)
