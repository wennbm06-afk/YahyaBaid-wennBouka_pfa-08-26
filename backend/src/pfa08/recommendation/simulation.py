"""Apprenant simulé INDÉPENDANT de BKT et de la formule de P2 (S5, contrôle de circularité).

Le tuteur suit l'apprenant avec BKT (a priori Python) et recommande avec P0, P1 ou P2 (R0-R2 en S5). L'apprenant,
lui, obéit à un autre modèle :
  * compétence latente theta_k dans [0, 1] ;
  * réponse : P(juste) = g + (1 - g - s) * sigmoïde(8 (theta_k - b_d)), b_d = 0,25 / 0,50 / 0,75
    selon la difficulté 1 / 2 / 3 (modèle logistique, pas de variable binaire de maîtrise) ;
  * apprentissage après chaque tentative : theta_k += eta (1 - theta_k) x adequation x preparation, où
      adequation = exp(-(b_d - theta_k - 0,1)^2 / (2 x 0,15^2))  (gain maximal un peu au-dessus du niveau),
      preparation = 1 si tous les prérequis OBLIGATOIRES ont theta >= 0,6, sinon 0,2 (effet de seuil).
Hypothèse forte : les arcs obligatoires du graphe sont supposés vrais. Les arcs « recommandée » et
« approfondissement », que P2 utilise, n'ont AUCUN effet dans le simulateur.
Ce simulateur ne mesure pas un bénéfice pédagogique réel : il vérifie que les politiques se comportent
de façon cohérente face à un apprenant dont elles ne connaissent pas le modèle.

S6 (protocole S6 §4.1) : la devinette g et le glissement s de l'apprenant sont paramétrables (variante de
robustesse g = 0,20, s = 0,10, lue dans configs/evaluation_s6.yaml) ; les valeurs par défaut sont celles de S5,
dont les sorties restent identiques.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass

from pfa08.domain_model.graph import Referentiel
from pfa08.knowledge_tracing.bkt import ParametresBKT
from pfa08.knowledge_tracing.etat import mettre_a_jour
from pfa08.recommendation.politiques import Contexte, Recommandeur

B_DIFF = {1: 0.25, 2: 0.50, 3: 0.75}
G_SIM, S_SIM, ETA = 0.10, 0.05, 0.15
SEUIL_PREREQ, SEUIL_REEL = 0.6, 0.9


@dataclass
class ResultatSimulation:
    maitrisees_fin: int          # compétences du noyau avec theta >= 0,9 à la fin
    pas_noyau_maitrise: int | None   # premier pas où tout le noyau a theta >= 0,9 (None si jamais)
    taux_hors_portee: float      # part des recommandations dont un prérequis obligatoire a theta < 0,6
    taux_deja_maitrise: float    # part des recommandations sur une compétence déjà à theta >= 0,9
    taux_reussite: float
    taux_arret_premature: float  # part des pas où le tuteur ne propose rien alors que le noyau n'est pas maîtrisé
    faux_maitrises_fin: int      # compétences du noyau que le tuteur déclare maîtrisées (sa règle) alors que theta < 0,9


def profil_initial(nom: str, ref: Referentiel, rng: random.Random) -> dict[str, float]:
    if nom == "debutant":
        return {c: min(0.15, max(0.0, rng.gauss(0.05, 0.03))) for c in ref.competences}
    if nom == "intermediaire":
        return {c: (min(1.0, max(0.0, rng.gauss(0.85, 0.05))) if ref.competences[c]["niveau"] == 1 else
                    min(0.3, max(0.0, rng.gauss(0.10, 0.05)))) for c in ref.competences}
    if nom == "lacunaire":
        return {c: (rng.uniform(0.0, 0.3) if rng.random() < 0.4 else rng.uniform(0.6, 0.95)) for c in ref.competences}
    raise ValueError(nom)


def p_juste(theta: float, d: int, g_sim: float = G_SIM, s_sim: float = S_SIM) -> float:
    """Probabilité qu'un apprenant de compétence latente theta réussisse un exercice de difficulté d.

    P(juste) = g + (1 - g - s) * sigmoïde(8 (theta - b_d)) ; g, s : devinette et glissement de l'APPRENANT simulé
    (rien à voir avec G et S de BKT, que le tuteur ignore ou estime autrement).
    """
    return g_sim + (1 - g_sim - s_sim) / (1 + math.exp(-8 * (theta - B_DIFF[d])))


def simuler(rec: Recommandeur, ref: Referentiel, theta0: dict[str, float], politique: str, mode: str,
            pas: int, graine: int, bkt: ParametresBKT, g_sim: float = G_SIM, s_sim: float = S_SIM) -> ResultatSimulation:
    """Simule `pas` recommandations d'une politique face à un apprenant de compétences initiales theta0.

    Le tuteur part de L0 = bkt.L0 sur toutes les compétences et met à jour ses priors avec BKT (a priori `bkt`) ;
    sa décision « maîtrisée » est celle de rec (règle). Réponses tirées avec Random(graine), choix de P0 avec
    Random(graine + 1). g_sim, s_sim : devinette et glissement de l'apprenant (défaut : S5).
    """
    rng_rep = random.Random(graine)          # mêmes tirages de réponses pour toutes les politiques (appariement)
    rng_pol = random.Random(graine + 1)
    theta = dict(theta0)
    ctx = Contexte({c: bkt.L0 for c in ref.competences}, [], mode)
    oblig = {c: [s for s, _, d in ref.graphe.in_edges(c, data=True) if d["type"] == "obligatoire"] for c in ref.competences}
    hors, deja, justes, arrets, n_rec, fin = 0, 0, 0, 0, 0, None
    for t in range(1, pas + 1):
        r = rec.recommander(ctx, politique, rng_pol)
        u = rng_rep.random()
        if r.exercice is None:
            arrets += any(theta[c] < SEUIL_REEL for c in ref.noyau)
            continue
        e, c = r.exercice, r.exercice.competence
        n_rec += 1
        hors += any(theta[s] < SEUIL_PREREQ for s in oblig[c])
        deja += theta[c] >= SEUIL_REEL
        ok = u < p_juste(theta[c], e.difficulte, g_sim, s_sim)
        justes += ok
        prep = 1.0 if all(theta[s] >= SEUIL_PREREQ for s in oblig[c]) else 0.2
        adeq = math.exp(-((B_DIFF[e.difficulte] - theta[c] - 0.1) ** 2) / (2 * 0.15 ** 2))
        theta[c] = min(1.0, theta[c] + ETA * (1 - theta[c]) * adeq * prep)
        ctx.maitrise[c] = mettre_a_jour(ctx.maitrise[c], ok, bkt).l_prior_suivant
        ctx.historique.append((e.id, ok))
        if fin is None and all(theta[k] >= SEUIL_REEL for k in ref.noyau):
            fin = t
    n = max(n_rec, 1)
    # Fausse maîtrise : le TUTEUR déclare la compétence maîtrisée (selon sa règle, protocole S6 §4.1) alors que
    # theta < 0,9. Avec la règle par défaut (seuil seul), c'est exactement l'indicateur de S5.
    declarees = rec.maitrisees(ctx)
    faux = sum(k in declarees and theta[k] < SEUIL_REEL for k in ref.noyau)
    return ResultatSimulation(sum(theta[k] >= SEUIL_REEL for k in ref.noyau), fin, hors / n, deja / n, justes / n,
                              arrets / pas, faux)


def simuler_oracle(ref: Referentiel, theta0: dict[str, float], pas: int, graine: int,
                   g_sim: float = G_SIM, s_sim: float = S_SIM) -> ResultatSimulation:
    """Contrôle de validité du simulateur : tuteur qui CONNAÎT theta. Il travaille la première compétence du noyau
    (ordre topologique) non maîtrisée dont les prérequis obligatoires sont acquis, à la difficulté la plus adaptée.
    Si cet oracle n'atteignait pas la maîtrise, l'échec des politiques ne serait pas interprétable."""
    from pfa08.domain_model.graph import ordre_topologique
    rng_rep = random.Random(graine)
    theta = dict(theta0)
    topo = [c for c in ordre_topologique(ref) if c in ref.noyau]
    oblig = {c: [s for s, _, d in ref.graphe.in_edges(c, data=True) if d["type"] == "obligatoire"] for c in ref.competences}
    justes, n_rec, fin = 0, 0, None
    for t in range(1, pas + 1):
        cand = [c for c in topo if theta[c] < SEUIL_REEL and all(theta[s] >= SEUIL_PREREQ for s in oblig[c])]
        u = rng_rep.random()
        if not cand:
            break
        c = cand[0]
        d = min((1, 2, 3), key=lambda d: abs(B_DIFF[d] - (theta[c] + 0.1)))
        n_rec += 1
        justes += u < p_juste(theta[c], d, g_sim, s_sim)
        adeq = math.exp(-((B_DIFF[d] - theta[c] - 0.1) ** 2) / (2 * 0.15 ** 2))
        theta[c] = min(1.0, theta[c] + ETA * (1 - theta[c]) * adeq)
        if fin is None and all(theta[k] >= SEUIL_REEL for k in ref.noyau):
            fin = t
    return ResultatSimulation(sum(theta[k] >= SEUIL_REEL for k in ref.noyau), fin, 0.0, 0.0, justes / max(n_rec, 1), 0.0, 0)
