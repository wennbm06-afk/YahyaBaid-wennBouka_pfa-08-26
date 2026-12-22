"""Parcours du démonstrateur : finir la compétence commencée avant d'en ouvrir une autre (PARCOURS-1, 22/12/2026).

Demande du binôme : « on ne doit pas passer à une compétence si on n'a pas réussi tous les exercices de la
compétence en cours, sauf si on passe par le choix sur la carte ; la compétence restera alors incomplète ».

Règle, appliquée seulement quand le tuteur choisit (sans objectif) et si demonstrateur.yaml l'active :
  - un exercice de la banque est « validé » s'il a été réussi, lui ou l'une de ses variantes (VAR-1) ; les
    réponses comptées sont celles de l'historique, donc jamais un exercice dont la correction a été vue (CORR-1) ;
  - la compétence en cours est celle de la dernière réponse comptée ;
  - tant qu'elle a des exercices non validés, le tuteur en propose un ; ensuite, la politique reprend la main.
Un exercice est « épuisé » quand sa correction et celles de toutes ses variantes ont été vues : il ne peut plus
être validé, il ne retient donc pas l'apprenant (la compétence reste incomplète).

Les politiques P0-P2 (recommendation/politiques.py, S5) ne sont pas modifiées : la règle les applique à une banque
réduite aux exercices restants, comme l'objectif (tuteur/objectif.py). L'évaluation scellée n'utilise pas ce module.
"""
from __future__ import annotations

from dataclasses import replace
from typing import Any

from pfa08.recommendation.politiques import Contexte, Recommandation, Recommandeur


def origine(exercice: dict[str, Any]) -> str:
    """Exercice de la banque dont dérive cet exercice (lui-même s'il n'est pas une variante)."""
    return exercice.get("origine", exercice["id"])


def exercices_valides(historique: list[tuple[str, bool]], trouver) -> set[str]:
    """Identifiants des exercices de la banque réussis, directement ou par une variante.

    trouver : exercice_id -> exercice (banque ou variante) ou None (identifiant inconnu, ignoré).
    """
    valides = set()
    for exercice_id, correct in historique:
        exercice = trouver(exercice_id)
        if correct and exercice is not None:
            valides.add(origine(exercice))
    return valides


def exercices_epuises(exercices: dict[str, dict], variantes: dict[str, dict], vues: set[str]) -> set[str]:
    """Exercices de la banque dont la correction et celles de toutes leurs variantes ont été vues."""
    return {e for e in exercices if e in vues
            and all(v["id"] in vues for v in variantes.values() if v["origine"] == e)}


def avancement(exercices: dict[str, dict], valides: set[str]) -> dict[str, dict[str, int]]:
    """Par compétence de la banque : nombre d'exercices validés et nombre total."""
    res: dict[str, dict[str, int]] = {}
    for e in exercices.values():
        a = res.setdefault(e["competence"], {"valides": 0, "total": 0})
        a["total"] += 1
        a["valides"] += e["id"] in valides
    return res


def recommander_dans_competence(recommandeur: Recommandeur, contexte: Contexte, politique: str,
                                historique: list[tuple[str, bool]], trouver, epuises: set[str]) -> Recommandation | None:
    """Exercice non validé de la compétence en cours, ou None si la règle ne retient pas l'apprenant.

    La politique demandée est appliquée à la banque réduite aux exercices restants ; si elle n'en rend aucun (par
    exemple, compétence déjà jugée maîtrisée par l'estimation BKT), le restant le plus proche de la difficulté
    visée est proposé. La justification porte en plus la clé "parcours" (compétence, validés, total).
    """
    if not historique:
        return None
    derniere = trouver(historique[-1][0])
    if derniere is None:
        return None
    competence = derniere["competence"]
    valides = exercices_valides(historique, trouver)
    de_c = [e for e in recommandeur.banque if e.competence == competence]
    restants = [e for e in de_c if e.id not in valides and e.id not in epuises]
    if not restants:
        return None
    rec = (Recommandeur(recommandeur.ref, restants, recommandeur.cfg, regle=recommandeur.regle)
           .recommander(contexte, politique))
    if rec.exercice is None:
        cible = recommandeur.difficulte_cible(recommandeur.m(contexte, competence))
        e = min(restants, key=lambda x: (abs(x.difficulte - cible), x.difficulte, x.id))
        # _justification : même forme que celle des politiques, pour que l'écran l'affiche à l'identique.
        rec = Recommandation("ok", politique, e, None, recommandeur._justification(contexte, competence, e))
    parcours = {"competence": competence, "valides": sum(e.id in valides for e in de_c), "total": len(de_c)}
    return replace(rec, justification=rec.justification | {"parcours": parcours})
