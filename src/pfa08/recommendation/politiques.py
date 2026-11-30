"""Politiques de recommandation d'exercices R0, R1, R2 (S5).

Toutes les politiques partagent la même étape de filtrage (candidats) :
  * compétence du noyau expérimental ;
  * compétence non maîtrisée (maîtrise < seuil) ;
  * prérequis bloquants maîtrisés — en mode "strict", tous les arcs obligatoires bloquent ;
    en mode "livre" (état livré), seuls les arcs obligatoires VALIDÉS bloquent ;
  * exercice différent du dernier exercice réalisé.
Elles diffèrent par le choix parmi les candidats :
  R0  tirage uniforme d'un exercice candidat (référence naïve) ;
  R1  compétence de maîtrise la plus faible, exercice à la difficulté cible ;
  R2  score par compétence = besoin x préparation x diversité, exercice à la difficulté cible, où
        besoin      = 1 - maîtrise,
        préparation = produit des maîtrises des compétences sources, élevées au poids du type d'arc,
        diversité   = facteur < 1 après k échecs consécutifs sur la compétence.
Chaque recommandation porte une justification (maîtrise, prérequis, difficulté, composantes du score).
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

from pfa08.domain_model.graph import Referentiel, prerequis_bloquants


@dataclass(frozen=True)
class Exercice:
    id: str
    competence: str
    difficulte: int


@dataclass
class Contexte:
    maitrise: dict[str, float]
    historique: list[tuple[str, bool]] = field(default_factory=list)   # (exercice_id, correct), du plus ancien au plus récent
    mode_graphe: str = "livre"


@dataclass
class Recommandation:
    statut: str                       # "ok" | "termine" | "aucun_candidat"
    politique: str
    exercice: Exercice | None = None
    score: float | None = None
    justification: dict = field(default_factory=dict)


def banque_controle(spec: dict) -> list[Exercice]:
    return [Exercice(f"SYN-{c}-{d}", c, d) for c in spec["competences"] for d in spec["difficultes"]]


class Recommandeur:
    def __init__(self, ref: Referentiel, banque: list[Exercice], config: dict):
        self.ref, self.banque, self.cfg = ref, banque, config
        self.seuil = config["seuil_maitrise"]
        self.par_id = {e.id: e for e in banque}

    # ---------- éléments communs
    def m(self, ctx: Contexte, c: str) -> float:
        return float(ctx.maitrise.get(c, self.cfg["bkt_apriori"]["L0"]))

    def difficulte_cible(self, m: float) -> int:
        a, b = self.cfg["paliers_difficulte"]
        return 1 if m < a else (2 if m < b else 3)

    def competences_candidates(self, ctx: Contexte) -> list[str]:
        maitrisees = {c for c in self.ref.competences if self.m(ctx, c) >= self.seuil}
        strict = ctx.mode_graphe == "strict"
        res = []
        for c in sorted(self.ref.noyau):
            if c in maitrisees:
                continue
            if prerequis_bloquants(self.ref, c, seulement_valides=not strict) <= maitrisees:
                res.append(c)
        return res

    def exercices_candidats(self, ctx: Contexte, competences: list[str]) -> list[Exercice]:
        dernier = ctx.historique[-1][0] if ctx.historique else None
        return [e for e in self.banque if e.competence in competences and e.id != dernier]

    def choisir_exercice(self, ctx: Contexte, c: str) -> Exercice | None:
        dernier = ctx.historique[-1][0] if ctx.historique else None
        cible = self.difficulte_cible(self.m(ctx, c))
        options = [e for e in self.banque if e.competence == c and e.id != dernier]
        if not options:
            return None
        return min(options, key=lambda e: (abs(e.difficulte - cible), e.difficulte, e.id))

    def prerequis(self, c: str) -> list[tuple[str, str]]:
        return sorted((s, d["type"]) for s, _, d in self.ref.graphe.in_edges(c, data=True))

    def preparation(self, ctx: Contexte, c: str) -> float:
        w = self.cfg["poids_arcs"]
        val = 1.0
        for s, t in self.prerequis(c):
            val *= self.m(ctx, s) ** w[t]
        return val

    def diversite(self, ctx: Contexte, c: str) -> float:
        k, f = self.cfg["diversite"]["echecs_consecutifs"], self.cfg["diversite"]["facteur"]
        sur_c = [ok for ex, ok in ctx.historique if ex in self.par_id and self.par_id[ex].competence == c]
        return f if len(sur_c) >= k and not any(sur_c[-k:]) else 1.0

    def _justification(self, ctx, c, e, **composantes):
        return {"competence": c, "maitrise": round(self.m(ctx, c), 4),
                "prerequis": [{"source": s, "type": t, "maitrise": round(self.m(ctx, s), 4)} for s, t in self.prerequis(c)],
                "difficulte_cible": self.difficulte_cible(self.m(ctx, c)), "difficulte": e.difficulte,
                "mode_graphe": ctx.mode_graphe, **{k: round(v, 4) for k, v in composantes.items()}}

    # ---------- politiques
    def recommander(self, ctx: Contexte, politique: str, rng: random.Random | None = None) -> Recommandation:
        comps = self.competences_candidates(ctx)
        if not comps:
            tout = all(self.m(ctx, c) >= self.seuil for c in self.ref.noyau)
            return Recommandation("termine" if tout else "aucun_candidat", politique)
        if politique == "R0":
            options = self.exercices_candidats(ctx, comps)
            if not options:
                return Recommandation("aucun_candidat", politique)
            e = (rng or random.Random(self.cfg["graine"])).choice(options)
            return Recommandation("ok", "R0", e, None, self._justification(ctx, e.competence, e, nb_candidats=len(options)))
        if politique == "R1":
            for c in sorted(comps, key=lambda c: (self.m(ctx, c), c)):
                e = self.choisir_exercice(ctx, c)
                if e:
                    return Recommandation("ok", "R1", e, 1 - self.m(ctx, c), self._justification(ctx, c, e, besoin=1 - self.m(ctx, c)))
            return Recommandation("aucun_candidat", politique)
        if politique == "R2":
            scores = []
            for c in comps:
                b, p, d = 1 - self.m(ctx, c), self.preparation(ctx, c), self.diversite(ctx, c)
                scores.append((b * p * d, c, b, p, d))
            for s, c, b, p, d in sorted(scores, key=lambda x: (-x[0], x[1])):
                e = self.choisir_exercice(ctx, c)
                if e:
                    return Recommandation("ok", "R2", e, s, self._justification(ctx, c, e, besoin=b, preparation=p, diversite=d, score=s))
            return Recommandation("aucun_candidat", politique)
        raise ValueError(f"politique inconnue : {politique}")
