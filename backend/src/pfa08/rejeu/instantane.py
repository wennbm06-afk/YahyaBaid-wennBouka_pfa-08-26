"""Instantané de non-régression de l'API : rejouer une liste d'appels et comparer les réponses.

Rôle : jouer, dans l'ordre, les appels de configs/instantane_api.yaml sur une application NEUVE en mémoire
(StockageMemoire : aucun serveur, aucun état antérieur), et enregistrer pour chacun l'entrée, le code HTTP et
le corps de la réponse ; enregistrer aussi le schéma OpenAPI. Deux instantanés se comparent appel par appel.
Le bac à sable exécute réellement le code soumis : voir la limite de délai dans configs/instantane_api.yaml.
RAG-9 bis (24/12/2026) : les champs dont la valeur change à chaque passage (champs_variables de configs/rejeu.yaml,
par exemple la date d'une réponse dans GET /historique) sont neutralisés, sans quoi deux passages différeraient toujours.
"""
from __future__ import annotations

from typing import Any

VALEUR_VARIABLE = "<variable>"

from pfa08.tuteur.banque import charger_banque_demonstrateur


def preparer_corps(corps: dict[str, Any] | None) -> dict[str, Any] | None:
    """Corps envoyé : `solution_de: EX-...` est remplacé par `code` = solution de référence de cet exercice."""
    if corps is None or "solution_de" not in corps:
        return corps
    solutions = {e["id"]: e["solution"] for e in charger_banque_demonstrateur()}
    envoye = {k: v for k, v in corps.items() if k != "solution_de"}
    envoye["code"] = solutions[corps["solution_de"]]
    return envoye


def neutraliser(contenu: Any, champs: frozenset[str]) -> Any:
    """Copie de contenu où la valeur de chaque clé de champs (à toute profondeur) est remplacée par VALEUR_VARIABLE."""
    if isinstance(contenu, dict):
        return {k: VALEUR_VARIABLE if k in champs and v is not None else neutraliser(v, champs) for k, v in contenu.items()}
    if isinstance(contenu, list):
        return [neutraliser(v, champs) for v in contenu]
    return contenu


def prendre_instantane(appels: list[dict[str, Any]], champs_variables: tuple[str, ...] = ()
                       ) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Joue les appels sur une application neuve ; renvoie (réponses, schéma OpenAPI).

    champs_variables : clés dont la valeur est neutralisée dans les réponses (voir neutraliser) ; vide par défaut.
    """
    champs = frozenset(champs_variables)
    from fastapi.testclient import TestClient

    from pfa08.api.app import creer_app
    from pfa08.api.stockage import StockageMemoire

    client = TestClient(creer_app(StockageMemoire()), raise_server_exceptions=False)
    reponses = []
    for i, appel in enumerate(appels, 1):
        corps = preparer_corps(appel.get("corps"))
        r = client.request(appel["methode"], appel["chemin"], json=corps)
        try:
            contenu = r.json()
        except ValueError:
            contenu = r.text
        reponses.append({"n": i, "methode": appel["methode"], "chemin": appel["chemin"], "corps": appel.get("corps"),
                         "statut_http": r.status_code, "reponse": neutraliser(contenu, champs)})
    return reponses, client.get("/openapi.json").json()


def comparer_instantanes(reference: list[dict], actuel: list[dict], openapi_ref: dict, openapi_actuel: dict) -> list[str]:
    """Écarts entre deux instantanés (liste vide : comportement identique)."""
    ecarts = []
    if len(reference) != len(actuel):
        ecarts.append(f"{len(reference)} appels de référence contre {len(actuel)}")
    for a, b in zip(reference, actuel):
        if (a["methode"], a["chemin"], a["corps"]) != (b["methode"], b["chemin"], b["corps"]):
            ecarts.append(f"appel {a['n']} : entrée différente ({a['methode']} {a['chemin']})")
        elif a["statut_http"] != b["statut_http"]:
            ecarts.append(f"appel {a['n']} {a['methode']} {a['chemin']} : HTTP {a['statut_http']} contre {b['statut_http']}")
        elif a["reponse"] != b["reponse"]:
            ecarts.append(f"appel {a['n']} {a['methode']} {a['chemin']} : réponse différente")
    if openapi_ref != openapi_actuel:
        ecarts.append("schéma OpenAPI différent")
    return ecarts
