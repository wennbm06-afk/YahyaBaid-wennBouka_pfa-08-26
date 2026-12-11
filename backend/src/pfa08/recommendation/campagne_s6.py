"""Campagne de simulation S6 : configurations du suivi x politiques x modes x profils x apprenants appariés.

Jalon : S6, étape d'évaluation (docs/protocole_s6.md §4). Tous les nombres (profils, effectifs, graines, variantes
du simulateur) viennent de configs/evaluation_s6.yaml, scellé.
Contenu :
  * graine_apprenant  : g = base + pas_profil x k + espacement x i (protocole §4.2) ;
  * simuler_apprenant : toutes les combinaisons pour UN apprenant (même theta initial, mêmes tirages) + l'oracle ;
  * executer_campagne : tous les apprenants, en parallèle si demandé ; résultat déterministe quel que soit
                        le nombre de processus (chaque apprenant ne dépend que de ses graines).
Flux aléatoires d'un apprenant : theta0 <- Random(g) ; réponses <- Random(g + 1) ; choix de P0 <- Random(g + 2)
(simuler() tire les réponses avec Random(graine) et la politique avec Random(graine + 1) : on lui passe g + 1).
"""
from __future__ import annotations

import random
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from typing import Any

from pfa08.domain_model.graph import Referentiel
from pfa08.knowledge_tracing.configurations import ConfigurationSuivi
from pfa08.recommendation.politiques import Exercice, Recommandeur
from pfa08.recommendation.simulation import profil_initial, simuler, simuler_oracle

ORACLE = "Oracle"      # étiquette de la ligne de contrôle (tuteur qui connaît theta), indépendante de la configuration


def graine_apprenant(graines: dict, k: int, i: int) -> int:
    """Graine de base g de l'apprenant i du profil k (protocole §4.2)."""
    return graines["base"] + graines["pas_profil"] * k + graines["espacement"] * i


def recommandeurs_par_configuration(ref: Referentiel, banque: list[Exercice], cfg_rec: dict,
                   confs: dict[str, ConfigurationSuivi]) -> dict[str, Recommandeur]:
    """Un recommandeur par configuration : même politique, même banque ; règle et a priori de la configuration."""
    return {n: Recommandeur(ref, banque, cfg_rec, regle=c.regle, apriori=c.apriori) for n, c in confs.items()}


def simuler_apprenant(ref: Referentiel, recs: dict[str, Recommandeur], confs: dict[str, ConfigurationSuivi],
                      sim: dict, k: int, i: int, pas: int, variante: str) -> list[dict[str, Any]]:
    """Toutes les combinaisons configuration x politique x mode pour l'apprenant i du profil k, plus l'oracle.

    sim     : section `simulation` de configs/evaluation_s6.yaml ;
    variante: "simulateur_principal" ou "simulateur_robustesse" (clé de sim donnant G_SIM et S_SIM).
    Renvoie une ligne par simulation (dictionnaire plat, prêt pour un DataFrame).
    """
    profil = sim["profils"][k]
    g = graine_apprenant(sim["graines"], k, i)
    theta0 = profil_initial(profil, ref, random.Random(g))
    bruit = sim[variante]
    cle = {"variante": variante, "pas": pas, "profil": profil, "apprenant": i, "graine": g}
    lignes = []
    for n, conf in confs.items():
        for mode in sim["modes"]:
            for pol in sim["politiques"]:
                r = simuler(recs[n], ref, theta0, pol, mode, pas, g + 1, conf.apriori, bruit["G_SIM"], bruit["S_SIM"])
                lignes.append({**cle, "configuration": n, "mode": mode, "politique": pol, **asdict(r)})
    r = simuler_oracle(ref, theta0, pas, g + 1, bruit["G_SIM"], bruit["S_SIM"])
    lignes.append({**cle, "configuration": ORACLE, "mode": "-", "politique": ORACLE, **asdict(r)})
    return lignes


# État des processus de travail (initialisé une fois par processus, pour ne pas renvoyer le graphe à chaque tâche).
_ETAT: dict[str, Any] = {}


def _initialiser(ref, banque, cfg_rec, confs, sim) -> None:
    _ETAT.update(ref=ref, confs=confs, sim=sim, recs=recommandeurs_par_configuration(ref, banque, cfg_rec, confs))


def _tache(args: tuple[int, int, int, str]) -> list[dict[str, Any]]:
    k, i, pas, variante = args
    return simuler_apprenant(_ETAT["ref"], _ETAT["recs"], _ETAT["confs"], _ETAT["sim"], k, i, pas, variante)


def executer_campagne(ref: Referentiel, banque: list[Exercice], cfg_rec: dict, confs: dict[str, ConfigurationSuivi],
                      sim: dict, pas: int, variante: str, processus: int = 1) -> list[dict[str, Any]]:
    """Simule tous les apprenants de tous les profils pour un horizon et une variante du simulateur.

    processus : nombre de processus (1 = séquentiel). L'ordre des lignes renvoyées ne dépend pas de ce nombre.
    """
    taches = [(k, i, pas, variante) for k in range(len(sim["profils"])) for i in range(sim["apprenants_par_profil"])]
    if processus <= 1:
        _initialiser(ref, banque, cfg_rec, confs, sim)
        resultats = [_tache(t) for t in taches]
    else:
        with ProcessPoolExecutor(processus, initializer=_initialiser,
                                 initargs=(ref, banque, cfg_rec, confs, sim)) as ex:
            resultats = list(ex.map(_tache, taches, chunksize=4))     # map conserve l'ordre des tâches
    return [ligne for lot in resultats for ligne in lot]
