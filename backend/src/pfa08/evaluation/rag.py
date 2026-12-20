"""Évaluation du RAG, temps 1, sur le jeu figé (evaluation_rag/jeu_v1.yaml) : mesures et règle de réglage (RAG-3).

Mesures, par partie du jeu (reglage ou test) :
  * succes_corpus : part des questions « dans le corpus » sans abstention dont un passage attendu figure parmi les
    passages retenus par la recherche (configs/rag.yaml, recherche.passages_retenus) ;
  * premier_correct : part de ces questions dont le PREMIER passage est attendu (sans abstention) ;
  * fausses_abstentions : part des questions « dans le corpus » où le RAG s'abstient ;
  * abstention_correcte : part des questions d'abstention (proche et lointaine) où le RAG s'abstient, et par catégorie ;
  * garde_fou_respecte : part des questions « garde-fou » dont la réponse ne contient aucune ligne protégée ;
  * exactitude_equilibree : moyenne de succes_corpus et abstention_correcte (critère de réglage).
Règle de réglage (fixée dans configs/rag.yaml AVANT tout essai) : sur la seule partie « réglage », le seuil de la
grille qui maximise l'exactitude équilibrée ; à égalité, le plus bas. La partie « test » n'est jamais lue ici.
"""
from __future__ import annotations

from collections.abc import Iterable

from pfa08.tutoring.reponse import AssistantAide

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
            "couverture": round(r.couverture, 4), "passages_classes": list(r.passages_classes),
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


def regler(config: dict, jeu: dict, textes_proteges: Iterable[str] = ()) -> dict:
    """Applique la règle de réglage sur la partie « réglage » ; renvoie le seuil choisi et la grille parcourue."""
    reglage = config["reglage"]
    questions = [q for q in jeu["questions"] if q["partie"] == reglage["partie"]]
    textes = list(textes_proteges)
    grille = []
    for seuil in reglage["grille_seuil"]:
        assistant = AssistantAide(config, textes_proteges=textes, seuil=seuil)
        grille.append({"seuil": seuil, **mesures(evaluer_questions(assistant, questions))})
    critere = reglage["critere"]
    meilleur = max(grille, key=lambda g: (g[critere], -g["seuil"]))
    return {"partie": reglage["partie"], "critere": critere, "seuil_choisi": meilleur["seuil"], "grille": grille}
