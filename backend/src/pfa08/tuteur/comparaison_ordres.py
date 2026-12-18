"""Comparaison descriptive des ordres de prérequis du mode objectif sur les mêmes états (S8, étape C2, 18/12/2026).

Plan fixé avant exécution dans configs/comparaison_c2.yaml (états, graines, ordres, mesures) ; aucun verdict.
Contenu :
  * etats_synthetiques : estimations de maîtrise tirées avec les profils du simulateur (historique vide) ;
  * propositions       : liste COMPLÈTE des prérequis proposés pour (état, objectif), dans un ordre donné ;
  * comparer           : une ligne par (état, objectif, ordre) avec les mesures de la configuration ;
  * resumer            : part de chaque mesure par ordre (tous profils, puis par profil).
Banque : celle du démonstrateur (banque réelle) ; configuration des politiques : configs/recommandation.yaml.
"""
from __future__ import annotations

import random
from dataclasses import replace
from typing import Any

import pandas as pd

from pfa08.domain_model.graph import Referentiel, prerequis_bloquants
from pfa08.recommendation.politiques import Contexte, Recommandeur
from pfa08.recommendation.simulation import profil_initial
from pfa08.tuteur.objectif import ParametresObjectif, recommander_vers_objectif


def etats_synthetiques(cfg: dict, ref: Referentiel, mode_graphe: str) -> list[tuple[str, int, Contexte]]:
    """(profil, rang, contexte) : maîtrises tirées par profil_initial avec la graine base + pas x k + espacement x i."""
    e, g = cfg["etats"], cfg["etats"]["graines"]
    res = []
    for k, profil in enumerate(e["profils"]):
        for i in range(e["par_profil"]):
            m = profil_initial(profil, ref, random.Random(g["base"] + g["pas_profil"] * k + g["espacement"] * i))
            res.append((profil, i, Contexte(m, [], mode_graphe)))
    return res


def propositions(rec: Recommandeur, ref: Referentiel, configuration: dict, ctx: Contexte, objectif: str,
                 politique: str, parametres: ParametresObjectif, ordre: str):
    """Résultat du mode objectif avec l'ordre demandé et TOUS les prérequis proposables (sans troncature)."""
    complet = replace(parametres, nb_prerequis_proposes=len(ref.competences), ordre_prerequis=ordre)
    return recommander_vers_objectif(rec, ref, configuration, ctx, objectif, politique, complet)


def comparer(rec: Recommandeur, ref: Referentiel, configuration: dict, cfg: dict,
             parametres: ParametresObjectif) -> pd.DataFrame:
    """Une ligne par (état, objectif, ordre) ; les couples sans prérequis proposable sont comptés, sans mesure."""
    lignes: list[dict[str, Any]] = []
    k = parametres.nb_prerequis_proposes
    for profil, i, ctx in etats_synthetiques(cfg, ref, configuration["mode_graphe_demonstrateur"]):
        maitrisees = rec.maitrisees(ctx)
        for objectif in sorted(ref.noyau):
            res = {o: propositions(rec, ref, configuration, ctx, objectif, cfg["politique"], parametres, o)
                   for o in cfg["ordres"]}
            liste_ref = [p.competence for p in res[cfg["reference"]].prerequis_proposes]
            oblig = {s for s, _, d in ref.graphe.in_edges(objectif, data=True) if d["type"] == "obligatoire"}
            for o, r in res.items():
                liste = [p.competence for p in r.prerequis_proposes]
                ligne = {"profil": profil, "etat": i, "objectif": objectif, "ordre": o, "version": r.ordre_version,
                         "proposables": len(liste), "signale": r.signalement is not None}
                if liste:
                    premier = r.prerequis_proposes[0]
                    ligne.update(
                        premier=premier.competence, premier_direct=premier.direct,
                        premier_obligatoire=premier.competence in oblig,
                        premier_accessible=prerequis_bloquants(ref, premier.competence, seulement_valides=False) <= maitrisees,
                        accord_premier=liste[0] == liste_ref[0], accord_k_premiers=liste[:k] == liste_ref[:k])
                lignes.append(ligne)
    return pd.DataFrame(lignes)


def resumer(df: pd.DataFrame, mesures: list[str]) -> dict:
    """Part de chaque mesure par ordre, sur les couples (état, objectif) ayant au moins un prérequis proposable."""
    avec = df[df.proposables > 0]

    def parts(s: pd.DataFrame) -> dict:
        return {o: {"couples": int(len(g)), **{m: round(float(g[m].astype(float).mean()), 4) for m in mesures}}
                for o, g in s.groupby("ordre")}
    return {"couples_total": int(len(df[df.ordre == df.ordre.iloc[0]])),
            "couples_avec_prerequis": int(len(avec[avec.ordre == avec.ordre.iloc[0]])),
            "tous": parts(avec), "par_profil": {p: parts(g) for p, g in avec.groupby("profil")}}
