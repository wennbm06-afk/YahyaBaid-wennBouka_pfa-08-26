"""Politiques de recommandation d'exercices P0, P1, P2 (S5 ; renommées en S6).

Jalon : S5 (politiques), S6 (renommage R0/R1/R2 -> P0/P1/P2, journal du 03/12/2026). L'encadrant numérote
ses recommandations R1 à R13 : les politiques prennent la lettre P pour éviter toute confusion. Les
rapports et les sorties de S5 (reports/s5/) gardent les anciens noms ; la correspondance est NOMS_S5.

Toutes les politiques partagent la même étape de filtrage (candidats) :
  * compétence du noyau expérimental ;
  * compétence non maîtrisée (maîtrise < seuil) ;
  * prérequis bloquants maîtrisés — en mode "strict", tous les arcs obligatoires bloquent ;
    en mode "livre" (état livré), seuls les arcs obligatoires VALIDÉS bloquent ;
  * exercice différent du dernier exercice réalisé.
Elles diffèrent par le choix parmi les candidats :
  P0  tirage uniforme d'un exercice candidat (référence naïve) ;
  P1  compétence de maîtrise la plus faible, exercice à la difficulté cible ;
  P2  score par compétence = besoin x préparation x diversité, exercice à la difficulté cible, où
        besoin      = 1 - maîtrise,
        préparation = produit des maîtrises des compétences sources, élevées au poids du type d'arc,
        diversité   = facteur < 1 après k échecs consécutifs sur la compétence.
Chaque recommandation porte une justification (maîtrise, prérequis, difficulté, composantes du score).

« Maîtrisée » est décidé par une RegleMaitrise (knowledge_tracing/regle_maitrise.py). Par défaut, c'est la règle
de S5 (seuil seul) ; le correctif (a) de S6 (protocole S6 §3.1) y ajoute une preuve sur un exercice difficile.
La décision sert au filtrage des candidats, au blocage par les prérequis et au statut « termine ».
S8, C1 (18/12/2026) : la règle peut aussi être RegleReussitesEspacees (D_E, protocole S7 §2.2), qui ne lit pas
l'estimation BKT ; le contrôle du seuil ne s'applique qu'aux règles à seuil. Rien ne change pour S5 et S6.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

from pfa08.domain_model.graph import Referentiel, prerequis_bloquants
from pfa08.knowledge_tracing.bkt import ParametresBKT
from pfa08.knowledge_tracing.regle_espacee import RegleReussitesEspacees
from pfa08.knowledge_tracing.regle_maitrise import RegleMaitrise

# Noms officiels des politiques depuis S6 : seule source de vérité (API, contrats, tests s'y réfèrent).
POLITIQUES: tuple[str, ...] = ("P0", "P1", "P2")
# Correspondance avec les noms utilisés dans le protocole, les scénarios et les rapports de S5 (scellés).
# Elle ne sert qu'à relire ou reproduire S5 : le backend refuse les anciens noms (décision du 03/12/2026).
NOMS_S5: dict[str, str] = {"R0": "P0", "R1": "P1", "R2": "P2"}


@dataclass(frozen=True)
class Exercice:
    """Métadonnées d'un exercice utiles à la recommandation : identifiant, compétence visée, difficulté (1 à 3)."""
    id: str
    competence: str
    difficulte: int


@dataclass
class Contexte:
    """État de l'apprenant vu par le recommandeur.

    maitrise   : probabilité de maîtrise par compétence (prior BKT, c'est-à-dire AVANT la prochaine réponse) ;
    historique : (exercice_id, correct), du plus ancien au plus récent ;
    mode_graphe: "livre" (seuls les arcs obligatoires validés bloquent) ou "strict" (tous les obligatoires).
    """
    maitrise: dict[str, float]
    historique: list[tuple[str, bool]] = field(default_factory=list)
    mode_graphe: str = "livre"


@dataclass
class Recommandation:
    """Résultat d'une politique : statut ("ok" | "termine" | "aucun_candidat"), exercice, score et justification."""
    statut: str
    politique: str
    exercice: Exercice | None = None
    score: float | None = None
    justification: dict = field(default_factory=dict)


def banque_controle(spec: dict) -> list[Exercice]:
    """Construit la banque synthétique de contrôle : un exercice SYN-<compétence>-<difficulté> par couple.

    spec : contenu de domain_model/exercises/banque_controle.yaml (clés "competences" et "difficultes").
    """
    return [Exercice(f"SYN-{c}-{d}", c, d) for c in spec["competences"] for d in spec["difficultes"]]


class Recommandeur:
    """Applique les politiques P0, P1, P2 à un contexte, à partir du référentiel, d'une banque et de la configuration.

    config : contenu de configs/recommandation.yaml (seuil de maîtrise, paliers de difficulté, poids des arcs,
             pénalité de diversité, a priori BKT, graine) ;
    regle  : décision « maîtrisée » ; None = règle de S5 (seuil de la configuration, sans preuve), ce qui laisse
             le comportement de S5 et du démonstrateur inchangé ;
    apriori: a priori BKT du suivi ; seul L0 sert ici (maîtrise d'une compétence jamais observée).
             None = `bkt_apriori` de la configuration (S5). Correctif (b) de S6 : a priori prudents.
    """

    def __init__(self, ref: Referentiel, banque: list[Exercice], config: dict,
                 regle: RegleMaitrise | RegleReussitesEspacees | None = None,
                 apriori: ParametresBKT | None = None) -> None:
        self.ref, self.banque, self.cfg = ref, banque, config
        # Sans ce paramètre, une compétence jamais observée recevrait le L0 de S5 même sous les a priori prudents.
        self.l0 = float(apriori.L0 if apriori is not None else config["bkt_apriori"]["L0"])
        self.seuil = config["seuil_maitrise"]
        self.regle = regle if regle is not None else RegleMaitrise(self.seuil)
        if isinstance(self.regle, RegleMaitrise) and self.regle.seuil != self.seuil:
            # Deux seuils différents rendraient la justification et la décision incohérentes.
            raise ValueError("le seuil de la règle de maîtrise doit être celui de la configuration")
        self.par_id = {e.id: e for e in banque}
        self.metadonnees = {e.id: (e.competence, e.difficulte) for e in banque}

    # ---------- éléments communs
    def m(self, ctx: Contexte, c: str) -> float:
        """Maîtrise estimée de c (prior BKT) ; L0 de l'a priori du suivi si la compétence n'a jamais été observée."""
        return float(ctx.maitrise.get(c, self.l0))

    def difficulte_cible(self, m: float) -> int:
        """Difficulté visée selon la maîtrise m : m < a -> 1 ; a <= m < b -> 2 ; m >= b -> 3 (paliers a, b de la config)."""
        a, b = self.cfg["paliers_difficulte"]
        return 1 if m < a else (2 if m < b else 3)

    def maitrisees(self, ctx: Contexte) -> set[str]:
        """Compétences du référentiel maîtrisées selon la règle (probabilité, et preuve si la règle l'exige)."""
        return self.regle.maitrisees({c: self.m(ctx, c) for c in self.ref.competences}, ctx.historique, self.metadonnees)

    def competences_candidates(self, ctx: Contexte) -> list[str]:
        """Compétences du noyau non maîtrisées dont les prérequis bloquants (selon le mode) sont maîtrisés, triées."""
        maitrisees = self.maitrisees(ctx)
        strict = ctx.mode_graphe == "strict"
        res = []
        for c in sorted(self.ref.noyau):
            if c in maitrisees:
                continue
            if prerequis_bloquants(self.ref, c, seulement_valides=not strict) <= maitrisees:
                res.append(c)
        return res

    def exercices_candidats(self, ctx: Contexte, competences: list[str]) -> list[Exercice]:
        """Exercices de la banque portant sur ces compétences, sauf le dernier exercice réalisé."""
        dernier = ctx.historique[-1][0] if ctx.historique else None
        return [e for e in self.banque if e.competence in competences and e.id != dernier]

    def choisir_exercice(self, ctx: Contexte, c: str) -> Exercice | None:
        """Exercice de c le plus proche de la difficulté cible (à égalité : le plus facile, puis l'identifiant).

        Le dernier exercice réalisé est exclu ; renvoie None si c n'a pas d'autre exercice.
        """
        dernier = ctx.historique[-1][0] if ctx.historique else None
        cible = self.difficulte_cible(self.m(ctx, c))
        options = [e for e in self.banque if e.competence == c and e.id != dernier]
        if not options:
            return None
        return min(options, key=lambda e: (abs(e.difficulte - cible), e.difficulte, e.id))

    def prerequis(self, c: str) -> list[tuple[str, str]]:
        """Prérequis directs de c : liste triée de (compétence source, type d'arc)."""
        return sorted((s, d["type"]) for s, _, d in self.ref.graphe.in_edges(c, data=True))

    def preparation(self, ctx: Contexte, c: str) -> float:
        """Préparation de c : produit sur les prérequis s de m(s) ** poids(type de l'arc s -> c)."""
        w = self.cfg["poids_arcs"]
        val = 1.0
        for s, t in self.prerequis(c):
            val *= self.m(ctx, s) ** w[t]
        return val

    def diversite(self, ctx: Contexte, c: str) -> float:
        """Facteur de diversité : f si les k dernières tentatives sur c sont toutes des échecs, 1 sinon."""
        k, f = self.cfg["diversite"]["echecs_consecutifs"], self.cfg["diversite"]["facteur"]
        sur_c = [ok for ex, ok in ctx.historique if ex in self.par_id and self.par_id[ex].competence == c]
        return f if len(sur_c) >= k and not any(sur_c[-k:]) else 1.0

    def _justification(self, ctx: Contexte, c: str, e: Exercice, **composantes: float) -> dict:
        return {"competence": c, "maitrise": round(self.m(ctx, c), 4),
                "prerequis": [{"source": s, "type": t, "maitrise": round(self.m(ctx, s), 4)} for s, t in self.prerequis(c)],
                "difficulte_cible": self.difficulte_cible(self.m(ctx, c)), "difficulte": e.difficulte,
                "mode_graphe": ctx.mode_graphe, **{k: round(v, 4) for k, v in composantes.items()}}

    # ---------- politiques
    def recommander(self, ctx: Contexte, politique: str, rng: random.Random | None = None) -> Recommandation:
        """Recommande un exercice selon la politique P0, P1 ou P2.

        ctx       : état de l'apprenant (maîtrises AVANT la prochaine réponse) ;
        politique : "P0", "P1" ou "P2". Les anciens noms R0-R2 sont refusés (ValueError) : voir NOMS_S5 ;
        rng       : générateur de P0 ; à défaut, Random(graine de la config), donc même tirage à chaque appel.
        Renvoie une Recommandation de statut "termine" si tout le noyau est maîtrisé, "aucun_candidat" si rien
        n'est accessible, "ok" sinon (avec exercice, score et justification).
        """
        if politique not in POLITIQUES:
            # Refus explicite plutôt qu'un alias silencieux : "R2" désigne aussi une recommandation de l'encadrant.
            raise ValueError(f"politique inconnue : {politique} (attendu : {', '.join(POLITIQUES)})")
        comps = self.competences_candidates(ctx)
        if not comps:
            tout = self.ref.noyau <= self.maitrisees(ctx)
            return Recommandation("termine" if tout else "aucun_candidat", politique)
        if politique == "P0":
            options = self.exercices_candidats(ctx, comps)
            if not options:
                return Recommandation("aucun_candidat", politique)
            e = (rng or random.Random(self.cfg["graine"])).choice(options)
            return Recommandation("ok", "P0", e, None, self._justification(ctx, e.competence, e, nb_candidats=len(options)))
        if politique == "P1":
            # score P1 = besoin = 1 - m(c) ; compétence la moins maîtrisée d'abord (à égalité : identifiant)
            for c in sorted(comps, key=lambda c: (self.m(ctx, c), c)):
                e = self.choisir_exercice(ctx, c)
                if e:
                    return Recommandation("ok", "P1", e, 1 - self.m(ctx, c), self._justification(ctx, c, e, besoin=1 - self.m(ctx, c)))
            return Recommandation("aucun_candidat", politique)
        # P2 : score(c) = (1 - m(c)) x préparation(c) x diversité(c) ; plus grand score d'abord (à égalité : identifiant)
        scores = []
        for c in comps:
            b, p, d = 1 - self.m(ctx, c), self.preparation(ctx, c), self.diversite(ctx, c)
            scores.append((b * p * d, c, b, p, d))
        for s, c, b, p, d in sorted(scores, key=lambda x: (-x[0], x[1])):
            e = self.choisir_exercice(ctx, c)
            if e:
                return Recommandation("ok", "P2", e, s, self._justification(ctx, c, e, besoin=b, preparation=p, diversite=d, score=s))
        return Recommandation("aucun_candidat", politique)
