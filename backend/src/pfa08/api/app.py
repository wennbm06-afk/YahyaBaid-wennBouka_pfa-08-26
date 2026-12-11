"""Création de l'application FastAPI du démonstrateur et branchement des routes.

Rôle : choisir le stockage, construire le tuteur (pfa08.tuteur.service) et inclure les routes de api/routes/.
Aucune route ni logique métier ici : depuis le découpage de l'étape 2 (journal du 11/12/2026), le parcours
réponse -> correction isolée -> mise à jour BKT persistée -> recommandation est dans le service du tuteur.
Jalons : S5 (démonstrateur, PostgreSQL), S6 (politiques P0-P2).

Persistance : PostgreSQL si la variable d'environnement PFA08_DSN est définie, mémoire sinon.
Lancer (depuis la racine du dépôt) : [PFA08_DSN=postgresql://...] uvicorn --app-dir backend/src pfa08.api.app:app
"""
from __future__ import annotations

import os

from fastapi import FastAPI

from pfa08.api.routes import etat, interactions, recommandations, sante
from pfa08.api.stockage import StockageMemoire, StockagePostgres
from pfa08.tuteur.service import Stockage, charger_tuteur

# Ordre d'inclusion = ordre des routes dans la documentation OpenAPI (le même qu'avant le découpage).
ROUTEURS = (sante.router, interactions.router, etat.router, recommandations.router)


def creer_app(stockage: Stockage | None = None) -> FastAPI:
    """Crée l'application, avec le stockage fourni ou celui que désigne l'environnement.

    Paramètre : stockage (tests) ; à défaut, StockagePostgres(PFA08_DSN), schéma initialisé, si la variable
        est définie, sinon StockageMemoire.
    Renvoie : l'application FastAPI ; app.state.stockage et app.state.tuteur sont posés pour les routes
        (api.dependances) et les tests.
    """
    if stockage is None:
        dsn = os.environ.get("PFA08_DSN")
        stockage = StockagePostgres(dsn) if dsn else StockageMemoire()
        if dsn:
            stockage.initialiser()
    app = FastAPI(title="PFA 08 — Tuteur pédagogique intelligent", version="0.5.0")
    app.state.stockage = stockage
    app.state.tuteur = charger_tuteur(stockage)
    for routeur in ROUTEURS:
        app.include_router(routeur)
    return app


app = creer_app()
