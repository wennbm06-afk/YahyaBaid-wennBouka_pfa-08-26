"""Vérifie le référentiel et exporte le tableau des arcs + une figure du graphe.

Usage : python backend/scripts/check_graph.py
Sorties : reports/graph/arcs.csv, reports/graph/verification.json, reports/figures/graphe_prerequis.png
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.domain_model.graph import charger_referentiel, ordre_topologique, verifier_referentiel  # noqa: E402

ref = charger_referentiel(RACINE_BACKEND / "domain_model")
erreurs = verifier_referentiel(ref)
arcs = pd.DataFrame(ref.arcs)
(RACINE_PROJET / "reports/graph").mkdir(parents=True, exist_ok=True)
arcs.to_csv(RACINE_PROJET / "reports/graph/arcs.csv", index=False)

resume = {
    "nb_competences": len(ref.competences),
    "nb_noyau": len(ref.noyau),
    "hors_noyau": sorted(set(ref.competences) - ref.noyau),
    "nb_arcs": len(ref.arcs),
    "arcs_par_type": arcs["type"].value_counts().to_dict(),
    "arcs_par_statut": arcs["statut"].value_counts().to_dict(),
    "acyclique": nx.is_directed_acyclic_graph(ref.graphe),
    "noeuds_isoles": [n for n in ref.graphe if ref.graphe.degree(n) == 0],
    "profondeur_max": nx.dag_longest_path_length(ref.graphe),
    "chemin_le_plus_long": nx.dag_longest_path(ref.graphe),
    "ordre_topologique": ordre_topologique(ref),
    "anomalies": erreurs,
}
(RACINE_PROJET / "reports/graph/verification.json").write_text(json.dumps(resume, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(resume, ensure_ascii=False, indent=2))

# Figure : disposition par niveau (génération topologique)
pos = {}
for i, gen in enumerate(nx.topological_generations(ref.graphe)):
    for j, n in enumerate(sorted(gen)):
        pos[n] = (j - len(gen) / 2, -i)
styles = {"obligatoire": ("#1f3b73", "solid"), "recommandee": ("#c27c0e", "dashed"), "approfondissement": ("#7a7a7a", "dotted")}
fig, ax = plt.subplots(figsize=(11, 8))
couleurs = ["#9ecae1" if n in ref.noyau else "#eeeeee" for n in ref.graphe]
nx.draw_networkx_nodes(ref.graphe, pos, node_color=couleurs, edgecolors="#333", node_size=900, ax=ax)
nx.draw_networkx_labels(ref.graphe, pos, font_size=9, ax=ax)
for t, (col, ls) in styles.items():
    e = [(u, v) for u, v, d in ref.graphe.edges(data=True) if d["type"] == t]
    nx.draw_networkx_edges(ref.graphe, pos, edgelist=e, edge_color=col, style=ls, arrows=True,
                           arrowsize=14, node_size=900, ax=ax, label=t)
from matplotlib.lines import Line2D  # noqa: E402
ax.legend(handles=[Line2D([0], [0], color=c, linestyle=ls, label=t) for t, (c, ls) in styles.items()], loc="lower left")
ax.set_title("Graphe de prérequis v1.1 — bleu : noyau expérimental, gris : extension")
ax.axis("off")
fig.tight_layout()
fig.savefig(RACINE_PROJET / "reports/figures/graphe_prerequis.png", dpi=150)
sys.exit(1 if erreurs else 0)
