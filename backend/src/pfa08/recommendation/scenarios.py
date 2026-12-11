"""Évaluation des politiques sur les scénarios de contrôle (domain_model/scenarios_recommandation.yaml).

Les scénarios et les propriétés ont été versionnés avant les politiques ; ce module ne fait que
traduire leurs attentes en vérifications, sans rien emprunter aux règles de calcul des politiques.
"""
from __future__ import annotations

from pfa08.domain_model.graph import Referentiel
from pfa08.recommendation.politiques import Contexte, Recommandation


def contexte(scn: dict, ref: Referentiel) -> Contexte:
    base = scn["maitrise"].get("base", 0.2)
    m = {c: float(scn["maitrise"].get(c, base)) for c in ref.competences}
    hist = [(h["exercice"], bool(h["correct"])) for h in scn.get("historique", [])]
    return Contexte(m, hist, scn["mode_graphe"])


def verifier(rec: Recommandation, ctx: Contexte, scn: dict, ref: Referentiel, seuil: float) -> list[str]:
    """Retourne la liste des propriétés ou attentes non respectées (liste vide = conforme)."""
    att = scn.get("attendu", {})
    if att.get("statut") == "termine":
        return [] if rec.statut == "termine" else ["attendu:statut_termine"]
    if rec.statut != "ok" or rec.exercice is None:
        return ["aucune_recommandation"]
    e, c = rec.exercice, rec.exercice.competence
    m = ctx.maitrise[c]
    ko = []
    if c not in ref.noyau:
        ko.append("P1")
    if m >= seuil:
        ko.append("P2")
    if ctx.mode_graphe == "strict":
        oblig = {s for s, _, d in ref.graphe.in_edges(c, data=True) if d["type"] == "obligatoire"}
        if any(ctx.maitrise[s] < seuil for s in oblig):
            ko.append("P3")
    if ctx.historique and e.id == ctx.historique[-1][0]:
        ko.append("P4")
    if m < 0.5 and e.difficulte > 2:
        ko.append("P5")
    if not {"maitrise", "prerequis", "difficulte"} <= set(rec.justification):
        ko.append("P6")
    if "competence_parmi" in att and c not in att["competence_parmi"]:
        ko.append("attendu:competence")
    if "difficulte_max" in att and e.difficulte > att["difficulte_max"]:
        ko.append("attendu:difficulte_max")
    if "difficulte_min" in att and e.difficulte < att["difficulte_min"]:
        ko.append("attendu:difficulte_min")
    if "niveau_competence_max" in att and ref.competences[c]["niveau"] > att["niveau_competence_max"]:
        ko.append("attendu:niveau")
    if "exercice_different_de" in att and e.id == att["exercice_different_de"]:
        ko.append("attendu:exercice_different")
    for cc, regle in att.get("si_competence", {}).items():
        if c == cc and "difficulte_max" in regle and e.difficulte > regle["difficulte_max"]:
            ko.append("attendu:si_competence")
    return ko
