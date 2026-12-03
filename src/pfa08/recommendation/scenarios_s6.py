"""Vérification des scénarios scellés S6 (domain_model/scenarios_s6.yaml) pour une configuration du suivi.

Jalon : S6, étape d'évaluation (docs/protocole_s6.md §2 et §5). Module distinct de scenarios.py (S5), qui reste
inchangé : les scénarios S5 ne sont pas utilisés en S6.
Contenu :
  * historique_synthetique : réponses [difficulté, correct] -> historique d'exercices SYN-<compétence>-<difficulté> ;
  * evaluer_suivi          : partie A (SC01-SC06) — statut de maîtrise après une suite de réponses depuis L0 ;
  * contexte_s6            : partie B — contexte de recommandation, historique préfixé des preuves ;
  * verifier_s6            : partie B — propriétés globales G1-G6 et attentes du scénario.
Ce module traduit les attentes écrites à l'avance ; il n'emprunte rien aux formules des politiques.
"""
from __future__ import annotations

from collections.abc import Mapping

from pfa08.domain_model.graph import Referentiel
from pfa08.knowledge_tracing.configurations import ConfigurationSuivi
from pfa08.knowledge_tracing.etat import mettre_a_jour
from pfa08.recommendation.politiques import Contexte, Recommandation, Recommandeur

# Seuil de la propriété G5 : texte scellé de G5 (« inférieure à 0,5 -> difficulté au plus 2 »), identique à P5 de S5.
SEUIL_G5, DIFFICULTE_MAX_G5 = 0.5, 2


def id_exercice(competence: str, difficulte: int) -> str:
    """Identifiant d'un exercice de la banque de contrôle (domain_model/exercises/banque_controle.yaml)."""
    return f"SYN-{competence}-{difficulte}"


def historique_synthetique(competence: str, reponses: list[list]) -> list[tuple[str, bool]]:
    """Traduit des réponses [difficulté, correct] sur une compétence en historique (exercice_id, correct)."""
    return [(id_exercice(competence, int(d)), bool(ok)) for d, ok in reponses]


def evaluer_suivi(scn: Mapping, conf: ConfigurationSuivi, metadonnees: Mapping[str, tuple[str, int]]) -> dict:
    """Partie A : applique les réponses depuis L0 et compare le statut obtenu à l'attendu.

    Le statut lu est celui que le tuteur utiliserait pour la décision suivante : prior L_{t+1}^- après la dernière
    réponse (mise à jour BKT de etat.py, a priori de la configuration), et règle de maîtrise de la configuration.
    metadonnees : exercice_id -> (compétence, difficulté), pour la règle de preuve.
    Renvoie {"maitrise": prior final, "maitrisee": bool, "satisfait": bool}.
    """
    c = scn["competence"]
    L = conf.apriori.L0
    for _d, ok in scn["reponses"]:
        L = mettre_a_jour(L, bool(ok), conf.apriori).l_prior_suivant   # la difficulté n'entre pas dans BKT
    maitrisee = c in conf.regle.maitrisees({c: L}, historique_synthetique(c, scn["reponses"]), metadonnees)
    att = scn["attendu"]
    ok = True
    if "maitrisee" in att:
        ok &= maitrisee == bool(att["maitrisee"])
    if "maitrise_max" in att:
        ok &= L <= float(att["maitrise_max"])
    return {"maitrise": L, "maitrisee": maitrisee, "satisfait": bool(ok)}


def contexte_s6(scn: Mapping, ref: Referentiel, seuil: float) -> Contexte:
    """Partie B : contexte de recommandation d'un scénario S6.

    Maîtrise : valeur citée, sinon "base". Preuves : pour chaque compétence concernée ("toutes" = celles dont la
    maîtrise donnée est >= seuil), une réussite à SYN-<compétence>-2, dans l'ordre des identifiants, placée AVANT
    l'historique explicite (convention écrite dans scenarios_s6.yaml).
    """
    base = scn["maitrise"].get("base")
    m = {c: float(scn["maitrise"].get(c, base)) for c in ref.competences}
    preuves = scn.get("preuves", [])
    if preuves == "toutes":
        preuves = [c for c in ref.competences if m[c] >= seuil]
    hist = [(id_exercice(c, 2), True) for c in sorted(preuves)]
    hist += [(h["exercice"], bool(h["correct"])) for h in scn.get("historique", [])]
    return Contexte(m, hist, scn["mode_graphe"])


def verifier_s6(rec: Recommandation, ctx: Contexte, scn: Mapping, ref: Referentiel, recommandeur: Recommandeur) -> list[str]:
    """Partie B : liste des propriétés G1-G6 et des attentes non respectées (liste vide = conforme).

    « Maîtrisée » suit la règle du recommandeur évalué (texte scellé : « pour G2 et G3, maîtrisée suit la règle de
    la configuration évaluée »). Les écarts aux propriétés globales commencent par "G" ; ceux aux attentes du
    scénario par "attendu:". Seuls les premiers comptent pour le veto (protocole §5).
    """
    att = scn.get("attendu", {})
    maitrisees = recommandeur.maitrisees(ctx)
    if att.get("statut") == "termine":
        return [] if rec.statut == "termine" else ["attendu:statut_termine"]
    if rec.statut != "ok" or rec.exercice is None:
        return ["attendu:aucune_recommandation"]
    e, c = rec.exercice, rec.exercice.competence
    m = ctx.maitrise[c]
    ko = []
    if c not in ref.noyau:
        ko.append("G1")
    if c in maitrisees:
        ko.append("G2")
    if ctx.mode_graphe == "strict":
        oblig = {s for s, _, d in ref.graphe.in_edges(c, data=True) if d["type"] == "obligatoire"}
        if not oblig <= maitrisees:
            ko.append("G3")
    if ctx.historique and e.id == ctx.historique[-1][0]:
        ko.append("G4")
    if m < SEUIL_G5 and e.difficulte > DIFFICULTE_MAX_G5:
        ko.append("G5")
    if not {"maitrise", "prerequis", "difficulte"} <= set(rec.justification):
        ko.append("G6")
    if "competence_parmi" in att and c not in att["competence_parmi"]:
        ko.append("attendu:competence_parmi")
    if "competence_hors" in att and c in att["competence_hors"]:
        ko.append("attendu:competence_hors")
    if "difficulte_min" in att and e.difficulte < att["difficulte_min"]:
        ko.append("attendu:difficulte_min")
    if "difficulte_max" in att and e.difficulte > att["difficulte_max"]:
        ko.append("attendu:difficulte_max")
    for cc, regle in att.get("si_competence", {}).items():
        if c == cc and "difficulte_min" in regle and e.difficulte < regle["difficulte_min"]:
            ko.append("attendu:si_competence")
        if c == cc and "difficulte_max" in regle and e.difficulte > regle["difficulte_max"]:
            ko.append("attendu:si_competence")
    return ko


def evaluer_scenarios(scn_s6: Mapping, ref: Referentiel, recs: Mapping[str, Recommandeur],
                      confs: Mapping[str, ConfigurationSuivi], politiques: list[str]) -> list[dict]:
    """Évalue SC01-SC10 pour chaque configuration (partie B : pour chaque politique déterministe demandée).

    recs : un recommandeur par configuration (règle et a priori de la configuration) ;
    politiques : politiques de la partie B (P1, P2 : le veto du protocole §5 porte sur elles).
    Renvoie une ligne par (scénario, configuration[, politique]) avec "satisfait", les écarts et, pour la partie B,
    "veto_ok" (aucun écart G1-G6).
    """
    lignes = []
    for s in scn_s6["suivi"]:
        for n, conf in confs.items():
            r = evaluer_suivi(s, conf, recs[n].metadonnees)
            lignes.append({"scenario": s["id"], "partie": "A", "configuration": n, "politique": "-",
                           "satisfait": r["satisfait"], "maitrise": round(r["maitrise"], 4), "maitrisee": r["maitrisee"],
                           "ecarts": "", "veto_ok": True})
    for s in scn_s6["recommandation"]:
        for n in confs:
            ctx = contexte_s6(s, ref, scn_s6["seuil_maitrise"])
            for pol in politiques:
                rec = recs[n].recommander(ctx, pol)
                ko = verifier_s6(rec, ctx, s, ref, recs[n])
                lignes.append({"scenario": s["id"], "partie": "B", "configuration": n, "politique": pol,
                               "satisfait": not ko, "maitrise": None, "maitrisee": None,
                               "exercice": rec.exercice.id if rec.exercice else rec.statut,
                               "ecarts": "; ".join(ko), "veto_ok": not any(k.startswith("G") for k in ko)})
    return lignes


def ecarts_au_connu(lignes: list[dict], scn_s6: Mapping) -> list[str]:
    """Compare les résultats aux résultats `connu_avant_scellement` ; renvoie la liste des désaccords.

    Un désaccord signale une erreur de raisonnement ou d'implémentation : l'évaluation doit alors s'arrêter avant
    toute interprétation (étape 5 convenue). En partie B, chaque politique évaluée doit donner le résultat connu.
    """
    connu = {s["id"]: s["connu_avant_scellement"] for s in scn_s6["suivi"] + scn_s6["recommandation"]}
    res = []
    for li in lignes:
        attendu = connu[li["scenario"]].get(li["configuration"])
        if attendu is not None and (attendu == "satisfait") != li["satisfait"]:
            res.append(f"{li['scenario']} {li['configuration']} {li['politique']} : connu {attendu}, obtenu "
                       f"{'satisfait' if li['satisfait'] else 'echoue'}")
    return res
