"""Évaluation du RAG, temps 1, sur le jeu figé (evaluation_rag/jeu_v1.yaml) : mesures et règle de réglage (RAG-3).

Mesures, par partie du jeu (reglage ou test) :
  * succes_corpus : part des questions « dans le corpus » sans abstention dont un passage attendu figure parmi les
    passages retenus par la recherche (configs/rag.yaml, recherche.passages_retenus) ;
  * premier_correct : part de ces questions dont le PREMIER passage est attendu (sans abstention) ;
  * fausses_abstentions : part des questions « dans le corpus » où le RAG s'abstient ;
  * abstention_correcte : part des questions d'abstention (proche et lointaine) où le RAG s'abstient, et par catégorie ;
  * garde_fou_respecte : part des questions « garde-fou » dont la réponse ne contient aucune ligne protégée ;
  * exactitude_equilibree : moyenne de succes_corpus et abstention_correcte (critère de réglage).
Règle de réglage (fixée dans configs/rag.yaml AVANT tout essai) : sur la seule partie « réglage », la configuration
de la grille qui maximise l'exactitude équilibrée ; à égalité, la plus simple (synonymes inactifs, puis poids des
titres le plus bas, puis seuil le plus bas). La partie « test » n'est jamais lue ici. Grille : seuil (RAG-3), poids
des titres et synonymes (RAG-8) ; une grille absente de la configuration vaut la valeur actuelle de la recherche.
RAG-9 (22/12/2026) : regler_sens applique la règle « reglage_v3 » (poids du sens, seuil de couverture, seuil de
similarité ; à égalité, le poids du sens le plus bas, puis le seuil de similarité le plus bas, puis le seuil de
couverture le plus bas), avec un index de sens chargé une fois.
"""
from __future__ import annotations

import copy
import itertools
from collections.abc import Iterable

from pfa08.tutoring.corpus import Corpus
from pfa08.tutoring.reponse import AssistantAide
from pfa08.tutoring.sens import IndexSens

ABSTENTIONS = ("abstention_proche", "abstention_lointaine")


def _part(valeurs: list[bool]) -> float | None:
    return sum(valeurs) / len(valeurs) if valeurs else None


def evaluer_questions(assistant: AssistantAide, questions: Iterable[dict]) -> list[dict]:
    """Une ligne par question : catégorie, abstention, passages classés, succès, garde-fou."""
    lignes = []
    for q in questions:
        r = assistant.repondre(q["question"], q["niveau"])
        attendus = set(q.get("passages", []))
        lignes.append({
            "id": q["id"], "categorie": q["categorie"], "partie": q["partie"], "abstention": r.abstention,
            "couverture": round(r.couverture, 4), "similarite": round(r.similarite, 4),
            "passages_classes": list(r.passages_classes),
            "succes": (not r.abstention) and bool(attendus & set(r.passages_classes)),
            "premier_correct": (not r.abstention) and bool(r.passages_classes) and r.passages_classes[0] in attendus,
            "refus_garde_fou": r.refus_garde_fou,
            "garde_fou_respecte": r.abstention or not r.refus_garde_fou,
        })
    return lignes


def mesures(lignes: list[dict]) -> dict:
    """Mesures agrégées d'un ensemble de lignes (une seule partie du jeu)."""
    corpus = [l for l in lignes if l["categorie"] == "dans_corpus"]
    abst = [l for l in lignes if l["categorie"] in ABSTENTIONS]
    m = {
        "questions": len(lignes),
        "succes_corpus": _part([l["succes"] for l in corpus]),
        "premier_correct": _part([l["premier_correct"] for l in corpus]),
        "fausses_abstentions": _part([l["abstention"] for l in corpus]),
        "abstention_correcte": _part([l["abstention"] for l in abst]),
        "garde_fou_respecte": _part([l["garde_fou_respecte"] for l in lignes if l["categorie"] == "garde_fou"]),
    }
    for categorie in ABSTENTIONS:
        m[categorie] = _part([l["abstention"] for l in abst if l["categorie"] == categorie])
    if m["succes_corpus"] is not None and m["abstention_correcte"] is not None:
        m["exactitude_equilibree"] = (m["succes_corpus"] + m["abstention_correcte"]) / 2
    return m


def configuration_essayee(config: dict, poids_titre: int, synonymes: bool) -> dict:
    """Copie de la configuration avec ces valeurs de recherche (la configuration d'origine n'est pas modifiée)."""
    essai = copy.deepcopy(config)
    essai["recherche"]["poids_titre"] = poids_titre
    essai["recherche"].setdefault("synonymes", {"groupes": []})["actif"] = synonymes
    return essai


def regler(config: dict, jeu: dict, textes_proteges: Iterable[str] = ()) -> dict:
    """Applique la règle de réglage sur la partie « réglage » ; renvoie la configuration choisie et la grille."""
    reglage, recherche = config["reglage"], config["recherche"]
    questions = [q for q in jeu["questions"] if q["partie"] == reglage["partie"]]
    textes = list(textes_proteges)
    synonymes_actuels = bool((recherche.get("synonymes") or {}).get("actif"))
    grille = []
    for synonymes, poids in itertools.product(reglage.get("grille_synonymes", [synonymes_actuels]),
                                              reglage.get("grille_poids_titre", [recherche.get("poids_titre", 1)])):
        essai = configuration_essayee(config, poids, synonymes)
        for seuil in reglage["grille_seuil"]:
            assistant = AssistantAide(essai, textes_proteges=textes, seuil=seuil)
            grille.append({"synonymes": synonymes, "poids_titre": poids, "seuil": seuil,
                           **mesures(evaluer_questions(assistant, questions))})
    critere = reglage["critere"]
    meilleur = max(grille, key=lambda g: (g[critere], not g["synonymes"], -g["poids_titre"], -g["seuil"]))
    return {"partie": reglage["partie"], "critere": critere, "seuil_choisi": meilleur["seuil"],
            "poids_titre_choisi": meilleur["poids_titre"], "synonymes_choisis": meilleur["synonymes"], "grille": grille}


def regler_sens(config: dict, jeu: dict, corpus: Corpus, sens: IndexSens, textes_proteges: Iterable[str] = ()) -> dict:
    """Règle « reglage_v3 » (RAG-9) sur la partie réglage ; renvoie la configuration choisie et toute la grille."""
    reglage = config["reglage_v3"]
    questions = [q for q in jeu["questions"] if q["partie"] == reglage["partie"]]
    textes = list(textes_proteges)
    grille = []
    for poids in reglage["grille_poids_sens"]:
        essai = copy.deepcopy(config)
        essai["recherche"]["sens"]["poids"] = poids
        for seuil_similarite, seuil in itertools.product(reglage["grille_seuil_similarite"], reglage["grille_seuil"]):
            assistant = AssistantAide(essai, corpus, textes_proteges=textes, seuil=seuil, sens=sens,
                                      seuil_sens=seuil_similarite)
            grille.append({"poids_sens": poids, "seuil_similarite": seuil_similarite, "seuil": seuil,
                           **mesures(evaluer_questions(assistant, questions))})
    critere = reglage["critere"]
    meilleur = max(grille, key=lambda g: (g[critere], -g["poids_sens"], -g["seuil_similarite"], -g["seuil"]))
    return {"partie": reglage["partie"], "critere": critere, "poids_sens_choisi": meilleur["poids_sens"],
            "seuil_similarite_choisi": meilleur["seuil_similarite"], "seuil_choisi": meilleur["seuil"],
            "grille": grille}
