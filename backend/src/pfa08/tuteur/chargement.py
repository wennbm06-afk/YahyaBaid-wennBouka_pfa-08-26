"""Construction du tuteur du démonstrateur à partir des fichiers de backend/ (configuration K_ref).

Sortie de tuteur/service.py le 22/12/2026 (PARCOURS-1) pour garder ce fichier sous 300 lignes, comme
limites_bac_a_sable.py (E8.2) ; service.charger_tuteur y renvoie, les imports existants restent valables.
"""
from __future__ import annotations

import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.domain_model.graph import charger_referentiel
from pfa08.knowledge_tracing.regle_maitrise import RegleMaitrise
from pfa08.tuteur.banque import charger_banque_demonstrateur
from pfa08.tuteur.objectif import ParametresObjectif
from pfa08.tuteur.service import (DOSSIER_REFERENTIEL, FICHIER_CONFIGURATION, FICHIER_DEMONSTRATEUR, LimitesBacASable,
                                  Stockage, Tuteur)
from pfa08.tuteur.variantes import charger_variantes_demonstrateur


def charger_tuteur(stockage: Stockage, regle: RegleMaitrise | None = None) -> Tuteur:
    """Construit le tuteur du démonstrateur à partir des fichiers de backend/ (configuration K_ref).

    Paramètres : stockage, déjà initialisé (schéma créé pour PostgreSQL) ; regle, None pour le démonstrateur
        (seuil seul), ou la règle du correctif (a) pour les tests de B4.
    Renvoie : un Tuteur prêt à servir les routes de l'API.
    """
    configuration = yaml.safe_load((RACINE_BACKEND / FICHIER_CONFIGURATION).read_text(encoding="utf-8"))
    demonstrateur = yaml.safe_load((RACINE_BACKEND / FICHIER_DEMONSTRATEUR).read_text(encoding="utf-8"))
    banque = charger_banque_demonstrateur()  # réunion des fichiers listés dans demonstrateur.yaml (13/12/2026)
    exercices = {e["id"]: e for e in banque}
    objectif = demonstrateur["objectif"]
    tuteur = Tuteur(stockage, configuration, exercices, charger_referentiel(RACINE_BACKEND / DOSSIER_REFERENTIEL),
                    LimitesBacASable(**demonstrateur["bac_a_sable"]),
                    ParametresObjectif(tuple(objectif["types_arcs_chemin"]), int(objectif["nb_prerequis_proposes"]),
                                       str(objectif["ordre_prerequis"])),
                    regle)
    tuteur.variantes = charger_variantes_demonstrateur(exercices)   # VAR-1 : hors recommandation
    tuteur.parcours_actif = bool(demonstrateur["parcours"]["finir_competence_en_cours"])   # PARCOURS-1
    tuteur.reponses_max = int(demonstrateur["historique"]["reponses_max"])                 # HISTO-1
    return tuteur
