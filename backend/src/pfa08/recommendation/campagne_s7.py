"""Campagne S7 : plan des combinaisons (phases 1 à 4) et simulations appariées par apprenant.

Jalon : S8, étape C1 (18/12/2026) ; docs/protocole_s7.md §4, §5 et §9, scellé le 16/12/2026 (commit 8632cdd).
Toutes les valeurs (règles, grille, a priori, politiques, graphes, simulateurs, profils, effectifs, graines, pas)
sont lues dans configs/evaluation_s7.yaml ; ce module n'en contient aucune.
Contenu :
  * Combinaison       : règle, a priori, politique, graphe, simulateur, horizon ;
  * plan_campagne     : combinaisons distinctes des 4 phases (une combinaison partagée par deux phases n'est
                        simulée qu'une fois) ; modalités non applicables retirées et listées ;
  * construire_regle  : D_BKT -> RegleMaitrise (seuil) ; D_E(n, d, e) -> RegleReussitesEspacees ;
  * executer_campagne : tous les apprenants, toutes les combinaisons, plus l'oracle par simulateur ;
                        résultat indépendant du nombre de processus (chaque apprenant ne dépend que de ses graines).
Graines (protocole §5) : g = base + pas_profil x k + espacement x i ; θ initial <- Random(g) ; réponses <-
Random(g + 1) ; choix de P0 <- Random(g + 2) (derouler tire les réponses avec Random(graine) et P0 avec
Random(graine + 1) : on lui passe g + 1, comme en S6).
Graphes : livre -> mode « livre » ; strict_historique -> mode « strict » ; arcs_obligatoires_valides -> non
applicable sans décision de l'encadrant au scellement (protocole §4) : il est alors retiré du plan.
"""
from __future__ import annotations

import random
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from typing import Any

from pfa08.domain_model.graph import Referentiel
from pfa08.knowledge_tracing.bkt import ParametresBKT
from pfa08.knowledge_tracing.regle_espacee import RegleReussitesEspacees
from pfa08.knowledge_tracing.regle_maitrise import RegleMaitrise
from pfa08.recommendation.politiques import Exercice, Recommandeur
from pfa08.recommendation.simulation import profil_initial, simuler_oracle
from pfa08.recommendation.simulation_s7 import simuler_s7

MODES_GRAPHE = {"livre": "livre", "strict_historique": "strict"}      # arcs_obligatoires_valides : voir module
NON_APPLICABLE = "arcs_obligatoires_valides"
ORACLE = "Oracle"


@dataclass(frozen=True)
class Combinaison:
    """Une condition simulée. regle : "D_BKT" ou "D_E" ; n, d, e : paramètres de D_E (None pour D_BKT)."""
    regle: str
    n: int | None
    d: int | None
    e: int | None
    apriori: str
    politique: str
    graphe: str
    simulateur: str
    pas: int

    @property
    def nom_regle(self) -> str:
        return "D_BKT" if self.regle == "D_BKT" else f"D_E({self.n},{self.d},{self.e})"


def graine_apprenant(graines: dict, k: int, i: int) -> int:
    """Graine de base g de l'apprenant i du profil k (protocole §5)."""
    return graines["base"] + graines["pas_profil"] * k + graines["espacement"] * i


def _regle(cfg: dict, nom: str, n=None, d=None, e=None) -> tuple:
    if nom == "D_BKT":
        return ("D_BKT", None, None, None)
    de = cfg["regles"]["D_E"]
    return ("D_E", n or de["n"], d or de["difficulte_min"], e or de["espacement"])


def plan_campagne(cfg: dict, arcs_valides: bool) -> tuple[list[Combinaison], list[str]]:
    """Combinaisons distinctes des phases 1 à 4, dans un ordre fixe, et liste des modalités non applicables.

    arcs_valides : vrai si la grille R8 contenait au moins une décision de l'encadrant au scellement.
    """
    ph = cfg["phases"]
    p1, p2, p3, p4 = ph["1_regle_parametres_fixes"], ph["2_parametres_regle_fixe"], ph["3_interactions"], ph["4_effet_du_graphe"]
    vues: dict[Combinaison, None] = {}

    def ajouter(regle: tuple, apriori, politique, graphe, simulateur, pas) -> None:
        vues.setdefault(Combinaison(*regle, apriori, politique, graphe, simulateur, pas), None)

    for pas in (p1["pas"], p1["pas_secondaire"]):
        for r in p1["regles"]:
            ajouter(_regle(cfg, r), p1["apriori"], p1["politique"], p1["graphe"], p1["simulateur"], pas)
    g = p2["grille"]
    for n in g["n"]:
        for d in g["difficulte_min"]:
            for e in g["espacement"]:
                ajouter(_regle(cfg, "D_E", n, d, e), p1["apriori"], p1["politique"], p1["graphe"], p1["simulateur"], p1["pas"])
    for r in p3["regles"]:
        for pol in p3["politiques"]:
            for ap in p3["apriori"]:
                for sim in p3["simulateurs"]:
                    ajouter(_regle(cfg, r), ap, pol, p1["graphe"], sim, p1["pas"])
    non_applicables = []
    for graphe in p4["graphes"]:
        if graphe == NON_APPLICABLE and not arcs_valides:
            non_applicables.append(graphe)
            continue
        if graphe not in MODES_GRAPHE:
            raise NotImplementedError(f"graphe {graphe} : décisions R8 présentes, modalité à implémenter")
        for r in p4["regles"]:
            ajouter(_regle(cfg, r), p1["apriori"], p1["politique"], graphe, p1["simulateur"], p1["pas"])
    return list(vues), non_applicables


def construire_regle(c: Combinaison, cfg: dict) -> RegleMaitrise | RegleReussitesEspacees:
    """Règle de décision d'une combinaison, depuis configs/evaluation_s7.yaml."""
    if c.regle == "D_BKT":
        return RegleMaitrise(float(cfg["regles"]["D_BKT"]["seuil"]))
    de = cfg["regles"]["D_E"]
    return RegleReussitesEspacees(c.n, c.d, c.e, bool(de["derniere_tentative_reussie"]))


def apriori(cfg: dict, nom: str) -> ParametresBKT:
    return ParametresBKT(**{k: float(v) for k, v in cfg["apriori"][nom].items()})


def recommandeurs(ref: Referentiel, banque: list[Exercice], cfg_rec: dict, cfg: dict,
                  combinaisons: list[Combinaison]) -> dict[tuple, Recommandeur]:
    """Un recommandeur par couple (règle, a priori) : même banque, même configuration des politiques (S6)."""
    res = {}
    for c in combinaisons:
        cle = (c.regle, c.n, c.d, c.e, c.apriori)
        if cle not in res:
            res[cle] = Recommandeur(ref, banque, cfg_rec, regle=construire_regle(c, cfg), apriori=apriori(cfg, c.apriori))
    return res


def simuler_apprenant(ref: Referentiel, recs: dict[tuple, Recommandeur], cfg: dict, combinaisons: list[Combinaison],
                      k: int, i: int, oracle_pas: int | None) -> list[dict[str, Any]]:
    """Toutes les combinaisons pour l'apprenant i du profil k (même θ initial, mêmes flux), plus l'oracle.

    oracle_pas : horizon de l'oracle (un par simulateur) ; None : pas d'oracle.
    Renvoie une ligne plate par simulation (TP, FP, FN, TN, MR, FM et mesures secondaires).
    """
    profil = cfg["profils"][k]
    g = graine_apprenant(cfg["graines"], k, i)
    theta0 = profil_initial(profil, ref, random.Random(g))
    seuil = float(cfg["seuil_theta_maitrise_reelle"])
    cle = {"profil": profil, "apprenant": i, "graine": g}
    lignes = []
    for c in combinaisons:
        bruit = cfg["simulateurs"][c.simulateur]
        r = simuler_s7(recs[(c.regle, c.n, c.d, c.e, c.apriori)], ref, theta0, c.politique, MODES_GRAPHE[c.graphe],
                       c.pas, g + 1, apriori(cfg, c.apriori), seuil, bruit["G_SIM"], bruit["S_SIM"])
        lignes.append({**cle, **asdict(c), "nom_regle": c.nom_regle, **asdict(r), "FM": r.FM, "MR": r.MR})
    if oracle_pas is not None:
        for nom, bruit in cfg["simulateurs"].items():
            o = simuler_oracle(ref, theta0, oracle_pas, g + 1, bruit["G_SIM"], bruit["S_SIM"])
            lignes.append({**cle, "regle": ORACLE, "simulateur": nom, "pas": oracle_pas, "nom_regle": ORACLE,
                           "MR": o.maitrisees_fin, "pas_noyau_maitrise": o.pas_noyau_maitrise})
    return lignes


_ETAT: dict[str, Any] = {}     # état des processus de travail (initialisé une fois par processus)


def _initialiser(ref, banque, cfg_rec, cfg, combinaisons) -> None:
    _ETAT.update(ref=ref, cfg=cfg, combinaisons=combinaisons,
                 recs=recommandeurs(ref, banque, cfg_rec, cfg, combinaisons))


def _tache(args: tuple[int, int, int | None]) -> list[dict[str, Any]]:
    k, i, oracle_pas = args
    return simuler_apprenant(_ETAT["ref"], _ETAT["recs"], _ETAT["cfg"], _ETAT["combinaisons"], k, i, oracle_pas)


def executer_campagne(ref: Referentiel, banque: list[Exercice], cfg_rec: dict, cfg: dict,
                      combinaisons: list[Combinaison], oracle_pas: int | None, processus: int = 1) -> list[dict[str, Any]]:
    """Simule tous les apprenants de tous les profils ; l'ordre des lignes ne dépend pas de `processus`."""
    taches = [(k, i, oracle_pas) for k in range(len(cfg["profils"])) for i in range(cfg["apprenants_par_profil"])]
    if processus <= 1:
        _initialiser(ref, banque, cfg_rec, cfg, combinaisons)
        resultats = [_tache(t) for t in taches]
    else:
        with ProcessPoolExecutor(processus, initializer=_initialiser,
                                 initargs=(ref, banque, cfg_rec, cfg, combinaisons)) as ex:
            resultats = list(ex.map(_tache, taches, chunksize=2))
    return [ligne for lot in resultats for ligne in lot]
