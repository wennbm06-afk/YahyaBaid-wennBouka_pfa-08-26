"""Simulation S7 : décision du tuteur croisée avec la vérité, et invariant θ (protocole S7 §2.4 et §3).

Jalon : S8, étape C1 (18/12/2026) ; docs/protocole_s7.md, scellé le 16/12/2026 (commit 8632cdd) avant ce code.
Contenu :
  * ResultatS7      : TP, FP, FN, TN sur les 15 compétences du noyau en fin d'horizon, et mesures secondaires ;
  * simuler_s7      : une simulation (même apprenant simulé et mêmes tirages que S5 et S6, via derouler) ;
  * invariant_theta : vrai si le tuteur fait exactement les mêmes choix et décisions quand θ est remplacé par
                      une autre valeur, à réponses identiques (contrôle V2).
Vérité (évaluation seulement) : c est réellement maîtrisée si θ_c >= seuil (0,9, configs/evaluation_s7.yaml).
Le tuteur ne reçoit que (exercice, réussite) : θ n'entre ni dans le recommandeur ni dans la règle.
"""
from __future__ import annotations

from dataclasses import dataclass

from pfa08.domain_model.graph import Referentiel
from pfa08.knowledge_tracing.bkt import ParametresBKT
from pfa08.recommendation.politiques import Recommandeur
from pfa08.recommendation.simulation import G_SIM, S_SIM, derouler


@dataclass
class ResultatS7:
    """Résultat d'une simulation S7 (protocole §3), en fin d'horizon, sur le noyau.

    TP : déclarée et réellement maîtrisée ; FP : déclarée, non maîtrisée (= FM de S6) ; FN : non déclarée,
    réellement maîtrisée ; TN : ni l'un ni l'autre. MR = TP + FN.
    Secondaires : arrêt prématuré (part des pas sans recommandation alors que le noyau n'est pas maîtrisé),
    recommandations sur compétence déjà à θ >= 0,9, réussite, recommandations hors de portée, premier pas où tout
    le noyau a θ >= 0,9, premier pas de statut « termine » (None : jamais).
    """
    TP: int
    FP: int
    FN: int
    TN: int
    taux_arret_premature: float
    taux_deja_maitrise: float
    taux_reussite: float
    taux_hors_portee: float
    pas_noyau_maitrise: int | None
    premier_termine: int | None

    @property
    def FM(self) -> int:
        return self.FP

    @property
    def MR(self) -> int:
        return self.TP + self.FN


def simuler_s7(rec: Recommandeur, ref: Referentiel, theta0: dict[str, float], politique: str, mode: str,
               pas: int, graine: int, bkt: ParametresBKT, seuil_reel: float,
               g_sim: float = G_SIM, s_sim: float = S_SIM) -> ResultatS7:
    """Simule un apprenant (mêmes conventions que simulation.simuler) et croise décision et vérité.

    rec : recommandeur portant la règle évaluée (D_BKT ou D_E) et les a priori du suivi ; graine : flux des
    réponses (graine) et de P0 (graine + 1) ; seuil_reel : θ minimal d'une compétence réellement maîtrisée.
    """
    d = derouler(rec, ref, theta0, politique, mode, pas, graine, bkt, g_sim, s_sim)
    declarees = rec.maitrisees(d.ctx)
    tp = fp = fn = tn = 0
    for c in ref.noyau:
        reelle, declaree = d.theta[c] >= seuil_reel, c in declarees
        tp += reelle and declaree
        fp += declaree and not reelle
        fn += reelle and not declaree
        tn += not reelle and not declaree
    n = max(d.n_rec, 1)
    return ResultatS7(tp, fp, fn, tn, d.arrets / pas, d.deja / n, d.justes / n, d.hors / n, d.fin, d.premier_termine)


def invariant_theta(rec: Recommandeur, ref: Referentiel, theta0: dict[str, float], autre_theta0: dict[str, float],
                    politique: str, mode: str, pas: int, graine: int, bkt: ParametresBKT,
                    g_sim: float = G_SIM, s_sim: float = S_SIM) -> bool:
    """Contrôle V2 (protocole S7 §2.4) pour un apprenant et une combinaison.

    1. simulation normale avec theta0 : trace pas à pas du tuteur et réponses obtenues ;
    2. même simulation avec autre_theta0, en imposant les mêmes réponses (theta évolue autrement) ;
    3. vrai si les traces (statut, exercice, réponse) et les compétences déclarées en fin d'horizon sont
       identiques. Si le tuteur demandait une réponse de plus qu'au premier passage, il dépendrait de θ : faux.
    """
    d1 = derouler(rec, ref, theta0, politique, mode, pas, graine, bkt, g_sim, s_sim, tracer=True)
    reponses = [ok for _, ex, ok in d1.trace if ex is not None]
    try:
        d2 = derouler(rec, ref, autre_theta0, politique, mode, pas, graine, bkt, g_sim, s_sim,
                      reponses_imposees=reponses, tracer=True)
    except IndexError:
        return False
    return d1.trace == d2.trace and rec.maitrisees(d1.ctx) == rec.maitrisees(d2.ctx)
