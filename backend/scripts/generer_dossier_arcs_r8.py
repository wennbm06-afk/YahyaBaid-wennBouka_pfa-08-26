"""S8, étape A2 — Dossier par arc et grille de décision R8 pour les 32 arcs du graphe de prérequis.

Rôle : réunir pour chaque arc ce que l'encadrant demande avant de décider (expertise S7, Q5) : objectif de la
compétence cible, type et justification actuels, exemple de tâche qui nécessite le prérequis, contre-exemple,
priorité, exercices de la banque qui mobilisent la source ; puis les colonnes vides « décision encadrant »
(obligatoire / recommandé / approfondissement / rejet), « motif » et « date ».
Entrées : domain_model/competences.yaml, domain_model/prerequis.yaml, la banque du démonstrateur (lue par
pfa08/tuteur/banque.py), scripts/donnees/revue_r8_arcs.yaml (textes du binôme).
Sorties : docs/grille_relecture_arcs_r8.csv (à remplir par l'encadrant) et docs/dossier_arcs_r8.md.
La grille de S5 (docs/grille_relecture_arcs.csv, 22 arcs obligatoires) n'est pas touchée : son empreinte est dans
reports/rejeu/empreintes.csv. Relancer ce script CONSERVE les décisions déjà inscrites dans la grille R8.
Priorité (règle de S5, étendue aux 32 arcs) : 1 = cible du noyau de niveau 1 ou 2 ; 2 = autre cible du noyau ;
3 = cible hors noyau. À priorité égale : arcs obligatoires (ceux qui peuvent bloquer) d'abord.
Usage : python backend/scripts/generer_dossier_arcs_r8.py
"""
import csv
import sys
from pathlib import Path

import networkx as nx
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.domain_model.graph import charger_referentiel  # noqa: E402
from pfa08.domain_model.revue_r8 import controler_graphe  # noqa: E402
from pfa08.tuteur.banque import charger_banque_demonstrateur  # noqa: E402

GRILLE = RACINE_PROJET / "docs/grille_relecture_arcs_r8.csv"
DOSSIER = RACINE_PROJET / "docs/dossier_arcs_r8.md"
TEXTES = RACINE_BACKEND / "scripts/donnees/revue_r8_arcs.yaml"
COLONNES_DECISION = ("decision_encadrant", "motif", "date_decision")
ORDRE_TYPES = {"obligatoire": 0, "recommandee": 1, "approfondissement": 2}
EFFET_TYPE = {"obligatoire": "bloque l'accès à la cible une fois validé",
              "recommandee": "influence le score de P2, ne bloque jamais",
              "approfondissement": "influence le score de P2, ne bloque jamais"}

ref = charger_referentiel(RACINE_BACKEND / "domain_model")
textes = yaml.safe_load(TEXTES.read_text(encoding="utf-8"))["arcs"]
banque = charger_banque_demonstrateur()
assert set(textes) == {f"{a['source']}->{a['cible']}" for a in ref.arcs}, "un texte par arc du graphe"

# Décisions déjà inscrites : conservées telles quelles (le script ne doit jamais effacer le travail de l'encadrant).
anciennes: dict[str, dict] = {}
if GRILLE.exists():
    with open(GRILLE, encoding="utf-8", newline="") as f:
        anciennes = {ligne["arc"]: ligne for ligne in csv.DictReader(f)}


def priorite(cible: str) -> int:
    """Règle de S5 : 1 = noyau et niveau <= 2 ; 2 = autre compétence du noyau ; 3 = hors noyau."""
    if cible not in ref.noyau:
        return 3
    return 1 if ref.competences[cible]["niveau"] <= 2 else 2


lignes = []
for a in ref.arcs:
    s, c = a["source"], a["cible"]
    t = textes[f"{s}->{c}"]
    exercices_c = [e for e in banque if e["competence"] == c]
    mobilisant = [e["id"] for e in exercices_c if s in e["prerequis_mobilises"]]
    arc = f"{s} -> {c}"
    lignes.append({
        "priorite": priorite(c), "arc": arc, "type_actuel": a["type"], "statut_actuel": a["statut"],
        "source": f"{s} {ref.competences[s]['nom']}", "cible": f"{c} {ref.competences[c]['nom']}",
        "objectif_cible": ref.competences[c]["description"], "justification_actuelle": a["justification"],
        "exemple": t["exemple"], "contre_exemple": t["contre_exemple"], "remarque_binome": t["remarque"],
        "exercices_cible_mobilisant_source": f"{len(mobilisant)}/{len(exercices_c)} " + " ".join(mobilisant),
        **{k: anciennes.get(arc, {}).get(k, "") for k in COLONNES_DECISION},
    })
lignes.sort(key=lambda x: (x["priorite"], ORDRE_TYPES[x["type_actuel"]], x["arc"]))
assert len(lignes) == 32

with open(GRILLE, "w", encoding="utf-8", newline="") as f:
    ecrivain = csv.DictWriter(f, fieldnames=list(lignes[0]))
    ecrivain.writeheader()
    ecrivain.writerows(lignes)

# ---------- Prérequis déclarés par les exercices sans chemin correspondant dans le graphe
sans_chemin = []
for e in banque:
    for p in e["prerequis_mobilises"]:
        if p not in ref.graphe.nodes or e["competence"] not in ref.graphe.nodes:
            continue
        if not ref.graphe.has_edge(p, e["competence"]):
            indirect = nx.has_path(ref.graphe, p, e["competence"])
            sans_chemin.append((e["id"], p, e["competence"], "chemin indirect" if indirect else "aucun chemin"))

# ---------- Contrôles automatiques au moment de la génération (mêmes fonctions que tests/test_revue_r8.py)
avec_exercice = {e["competence"] for e in banque}
controles = {mode: controler_graphe(ref, avec_exercice, seulement_valides=(mode == "livré"))
             for mode in ("livré", "strict")}

# ---------- Dossier Markdown
n_types = {t: sum(1 for x in lignes if x["type_actuel"] == t) for t in ORDRE_TYPES}
n_prio = {p: sum(1 for x in lignes if x["priorite"] == p) for p in (1, 2, 3)}
md = [
    "# Dossier par arc du graphe de prérequis — revue R8",
    "",
    "> Fichier généré par `backend/scripts/generer_dossier_arcs_r8.py` (S8, étape A2) ; ne pas l'éditer à la main.",
    "> Les décisions s'inscrivent dans `docs/grille_relecture_arcs_r8.csv`, colonnes `decision_encadrant`, `motif`, `date_decision`.",
    "",
    "## Objet",
    "",
    "L'expertise S7 (Q5) demande un dossier par arc avant toute décision R8. Ce document le fournit pour les "
    f"{len(lignes)} arcs de `backend/domain_model/prerequis.yaml` : {n_types['obligatoire']} obligatoires, "
    f"{n_types['recommandee']} recommandés, {n_types['approfondissement']} d'approfondissement. Tous ont le statut "
    "« propose » : aucun n'a été validé, donc aucun ne bloque dans le démonstrateur (état livré).",
    "",
    "Les exemples, contre-exemples et remarques sont du binôme. Pour les 22 arcs obligatoires, ils reprennent la "
    "grille de S5 (`docs/grille_relecture_arcs.csv`, inchangée car son empreinte est archivée). "
    "Une remarque n'est pas une décision.",
    "",
    "## Comment décider",
    "",
    "| Valeur de `decision_encadrant` | Effet quand la décision est appliquée |",
    "|---|---|",
    "| `obligatoire` | arc « obligatoire » validé : bloque l'accès à la cible tant que la source n'est pas maîtrisée |",
    "| `recommandé` | arc « recommandee » validé : influence le score de P2, ne bloque jamais |",
    "| `approfondissement` | arc « approfondissement » validé : influence le score de P2, ne bloque jamais |",
    "| `rejet` | arc retiré du graphe |",
    "| (vide) | arc non examiné : inchangé, statut « propose » |",
    "",
    "Les décisions ne modifient pas `prerequis.yaml` d'elles-mêmes : le binôme les reporte ensuite, en citant la "
    "grille dans `docs/journal_decisions.md`. Avant ce report, le test `backend/tests/test_revue_r8.py` applique "
    "la grille à une copie du graphe et vérifie : graphe acyclique ; chaque compétence du noyau accessible ; "
    "chaque chemin réalisable avec les exercices disponibles ; repli défini quand aucun exercice n'est accessible. "
    "Commande : `cd backend && python -m pytest -q tests/test_revue_r8.py`.",
    "",
    f"Priorité : 1 = cible du noyau de niveau 1 ou 2 ({n_prio[1]} arcs) ; 2 = autre cible du noyau ({n_prio[2]}) ; "
    f"3 = cible hors noyau ({n_prio[3]}). Règle de S5 étendue aux 32 arcs ; à priorité égale, les arcs "
    "obligatoires viennent d'abord, car ce sont les seuls qui peuvent bloquer.",
    "",
    "## Vue d'ensemble",
    "",
    "| Priorité | Arc | Type actuel | Effet actuel du type | Exercices de la cible qui mobilisent la source |",
    "|---|---|---|---|---|",
]
for x in lignes:
    md.append(f"| {x['priorite']} | {x['arc']} | {x['type_actuel']} | {EFFET_TYPE[x['type_actuel']]} | "
              f"{x['exercices_cible_mobilisant_source']} |")
md += ["", "## Dossier arc par arc", ""]
for i, x in enumerate(lignes, 1):
    md += [
        f"### {i}. {x['arc']} — {x['source']} → {x['cible']}",
        "",
        f"- **Priorité** : {x['priorite']}",
        f"- **Objectif de la cible** : {x['objectif_cible']}",
        f"- **Type actuel** : {x['type_actuel']} (statut {x['statut_actuel']})",
        f"- **Justification actuelle** : {x['justification_actuelle']}",
        f"- **Exemple de tâche qui nécessite le prérequis** : {x['exemple']}",
        f"- **Contre-exemple éventuel** : {x['contre_exemple']}",
        f"- **Remarque du binôme** : {x['remarque_binome']}",
        f"- **Exercices de la cible qui déclarent la source** : {x['exercices_cible_mobilisant_source']}",
        f"- **Décision de l'encadrant** : {x['decision_encadrant'] or '—'} · **Motif** : {x['motif'] or '—'} · "
        f"**Date** : {x['date_decision'] or '—'}",
        "",
    ]
md += [
    "## Prérequis déclarés par les exercices sans arc direct dans le graphe",
    "",
    "Constat, sans décision : chaque exercice déclare des `prerequis_mobilises` ; ceux-ci ne correspondent pas "
    "toujours à un arc du graphe. Un arc éventuel à ajouter relève de l'encadrant.",
    "",
    "| Exercice | Prérequis déclaré | Compétence de l'exercice | Dans le graphe |",
    "|---|---|---|---|",
    *[f"| {e} | {p} | {c} | {k} |" for e, p, c, k in sans_chemin],
    "",
    "## Contrôles automatiques à la génération (graphe livré, décisions non appliquées)",
    "",
    *[f"- Mode {mode} : " + ("aucune anomalie (acyclique, noyau accessible, chemins réalisables avec la banque du "
                             "démonstrateur)" if not an else "; ".join(an)) for mode, an in controles.items()],
    "",
]
DOSSIER.write_text("\n".join(md), encoding="utf-8")
print(f"{len(lignes)} arcs ; priorités {n_prio} ; prérequis sans arc direct : {len(sans_chemin)} ; "
      f"contrôles : {({m: len(a) for m, a in controles.items()})}")
