"""Persistance du démonstrateur (recommandation R9 de l'expertise S4) : point d'entrée unique.

Deux implémentations du même contrat (tuteur/contrat_stockage.py) :
  * StockageMemoire   — tests unitaires et démonstration sans base (api/stockage_memoire.py) ;
  * StockagePostgres  — PostgreSQL (sql/schema.sql), activé par la variable d'environnement PFA08_DSN
    (api/stockage_postgres.py, dont l'en-tête liste les garanties).
Le 17/12/2026 (S8, étape B3), ce fichier, devenu trop long, a été découpé en trois modules ; il réexporte leurs noms
pour que les imports existants (from pfa08.api.stockage import ...) restent valables.
"""
from pfa08.api.stockage_commun import ESPACE_PSEUDO, Enregistrement, uuid_apprenant
from pfa08.api.stockage_memoire import StockageMemoire
from pfa08.api.stockage_postgres import StockagePostgres

__all__ = ["ESPACE_PSEUDO", "Enregistrement", "StockageMemoire", "StockagePostgres", "uuid_apprenant"]
