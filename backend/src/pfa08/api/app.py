"""Création de l'application FastAPI du démonstrateur et branchement des routes.

Rôle : choisir le stockage, construire le tuteur (pfa08.tuteur.service), inclure les routes de api/routes/ et
n'autoriser par CORS que l'interface apprenant (configs/demonstrateur.yaml, étape 3).
Aucune route ni logique métier ici : depuis le découpage de l'étape 2 (journal du 11/12/2026), le parcours
réponse -> correction isolée -> mise à jour BKT persistée -> recommandation est dans le service du tuteur.
Jalons : S5 (démonstrateur, PostgreSQL), S6 (politiques P0-P2), RAG-4 (POST /aide, 20/12/2026).

Persistance : PostgreSQL si la variable d'environnement PFA08_DSN est définie, mémoire sinon.
Lancer (depuis la racine du dépôt) : [PFA08_DSN=postgresql://...] uvicorn --app-dir backend/src pfa08.api.app:app
"""
from __future__ import annotations

import os
from typing import Any

import yaml
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from pfa08.api.routes import aide, competences, etat, exercices, interactions, recommandations, sante
from pfa08.api.stockage import StockageMemoire, StockagePostgres
from pfa08.chemins import RACINE_BACKEND
from pfa08.tuteur.aide import charger_assistant
from pfa08.tuteur.service import FICHIER_DEMONSTRATEUR, Stockage, charger_tuteur

# Ordre d'inclusion = ordre des routes dans la documentation OpenAPI (les quatre premières : ordre d'avant le
# découpage ; puis les routes de l'étape 3 ; puis POST /aide, RAG-4).
ROUTEURS = (sante.router, interactions.router, etat.router, recommandations.router, competences.router,
            exercices.router, aide.router)


def lire_configuration() -> dict[str, Any]:
    """Lit configs/demonstrateur.yaml (titre, version, origines CORS, limites du bac à sable)."""
    return yaml.safe_load((RACINE_BACKEND / FICHIER_DEMONSTRATEUR).read_text(encoding="utf-8"))


def creer_app(stockage: Stockage | None = None) -> FastAPI:
    """Crée l'application, avec le stockage fourni ou celui que désigne l'environnement.

    Paramètre : stockage (tests) ; à défaut, StockagePostgres(PFA08_DSN), schéma initialisé, si la variable
        est définie, sinon StockageMemoire.
    Renvoie : l'application FastAPI ; app.state.stockage, app.state.tuteur et app.state.assistant (aide, RAG
        temps 1 ; refus de démarrer si le corpus diffère de son manifeste) sont posés pour les routes
        (api.dependances) et les tests.
    """
    if stockage is None:
        dsn = os.environ.get("PFA08_DSN")
        stockage = StockagePostgres(dsn) if dsn else StockageMemoire()
        if dsn:
            stockage.initialiser()
    configuration = lire_configuration()
    app = FastAPI(title=configuration["application"]["titre"], version=configuration["application"]["version"])
    # Le navigateur n'autorise l'interface apprenant à appeler l'API que si son origine est listée ici.
    # Méthodes et en-têtes réduits à ce que le frontend utilise ; aucun cookie (allow_credentials=False).
    app.add_middleware(CORSMiddleware, allow_origins=configuration["cors"]["origines_autorisees"],
                       allow_methods=["GET", "POST"], allow_headers=["Content-Type"], allow_credentials=False)
    app.state.stockage = stockage
    app.state.tuteur = charger_tuteur(stockage)
    app.state.assistant = charger_assistant()
    for routeur in ROUTEURS:
        app.include_router(routeur)
    return app


app = creer_app()
