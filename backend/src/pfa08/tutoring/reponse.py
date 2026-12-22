"""Réponse d'aide du temps 1 (RAG-3) : extraits cités du corpus, ou abstention ; jamais de texte inventé.

Pour une question et un niveau d'aide :
  1. recherche BM25 des `recherche.passages_retenus` meilleurs passages ;
  2. abstention si aucun passage, ou si la couverture du meilleur passage est sous `recherche.seuil_abstention` ;
  3. sinon, pour les `passages` premiers passages du niveau, les `paragraphes` paragraphes qui partagent le plus de
     termes avec la question, dans l'ordre du texte, le tout tronqué à `caracteres_max` (configs/rag.yaml) ;
  4. garde-fou : si la réponse contient une ligne protégée de la banque, abstention (et `refus_garde_fou` vrai).
Temps 2 (RAG-6) : si un rédacteur (redaction.py, modèle local) est fourni, il rédige la réponse à partir des mêmes
passages, une fois l'étape 2 passée ; sa réponse passe le garde-fou. S'il est indisponible ou refusé, la réponse
extractive (étapes 3 et 4) est renvoyée ; `source` et `repli` le disent. Les citations sont les mêmes.
RAG-9 (22/12/2026) : si un index de sens (sens.py) est fourni, la recherche combine mots et sens (recherche.py),
et l'étape 2 s'abstient aussi si la similarité du meilleur passage est sous `recherche.sens.seuil_similarite`.
Sans index de sens (valeur par défaut, et cas des tests), le comportement est celui de RAG-8.
UI-7 (22/12/2026) : avec `reponse.joindre_exemple_annonce`, un paragraphe retenu qui finit par « : » est suivi du
bloc de code qui le suit dans le passage (l'exemple qu'il annonce) ; aucun mot n'est ajouté au corpus.
Chaque passage utilisé est cité (document, version, passage). Le résultat garde aussi les passages classés et la
couverture : ils servent à l'évaluation (scripts/evaluer_rag.py), pas à l'API.
"""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from pfa08.tutoring.corpus import Corpus, Passage, charger_corpus, lire_config
from pfa08.tutoring.garde_fous import contient_protege, lignes_protegees
from pfa08.tutoring.modele import ModeleIndisponible
from pfa08.tutoring.recherche import Index
from pfa08.tutoring.redaction import Redacteur
from pfa08.tutoring.sens import IndexSens
from pfa08.tutoring.texte import mots


@dataclass(frozen=True)
class CitationInterne:
    document: str
    version: str
    passage_id: str


@dataclass(frozen=True)
class ReponseInterne:
    reponse: str
    citations: tuple[CitationInterne, ...]
    abstention: bool
    refus_garde_fou: bool
    passages_classes: tuple[str, ...]     # identifiants retrouvés par la recherche, du meilleur au moins bon
    couverture: float                     # couverture du meilleur passage (0 si aucun)
    similarite: float = 0.0               # similarité de sens du meilleur passage (RAG-9 ; 0 sans index de sens)
    source: str = "extrait"               # "extrait" (temps 1) ou "modele" (temps 2)
    repli: str | None = None              # pourquoi le temps 2 n'a pas servi : "indisponible" ou "garde_fou"


def _tronquer(texte: str, maximum: int) -> str:
    if len(texte) <= maximum:
        return texte
    coupe = texte[:maximum].rsplit(None, 1)[0]
    return coupe + " …"


class AssistantAide:
    """Assistant du temps 1 : corpus contrôlé, index BM25, garde-fou ; aucune dépendance au suivi ni à l'API."""

    def __init__(self, config: dict | None = None, corpus: Corpus | None = None,
                 textes_proteges: Iterable[str] = (), seuil: float | None = None,
                 redacteur: Redacteur | None = None, sens: IndexSens | None = None,
                 seuil_sens: float | None = None):
        self.config = config or lire_config()
        self.corpus = corpus or charger_corpus(self.config)
        self.index = Index(self.corpus, self.config, sens)
        # Second seuil (RAG-9) : seulement avec un index de sens ; 0 le désactive.
        config_sens = self.config["recherche"].get("sens") or {}
        self.seuil_sens = 0.0 if sens is None else (seuil_sens if seuil_sens is not None
                                                     else config_sens.get("seuil_similarite", 0.0))
        self.seuil = seuil if seuil is not None else self.config["recherche"]["seuil_abstention"]
        if self.seuil is None:
            raise ValueError("seuil_abstention non fixé (configs/rag.yaml) : appliquer d'abord la règle de réglage")
        self.redacteur = redacteur
        self.protegees = lignes_protegees(textes_proteges, self.config["garde_fou"]["longueur_min_ligne"])

    def _extrait(self, passage: Passage, termes: set[str], paragraphes: int) -> str:
        bruts = [b for b in passage.texte.split("\n\n") if b.strip()]
        blocs = [b.strip() for b in bruts]
        notes = [(len(termes & set(mots(b, self.config["normalisation"]))), i) for i, b in enumerate(blocs)]
        choisis = sorted(i for n, i in sorted(notes, key=lambda x: (-x[0], x[1]))[:paragraphes] if n > 0)
        if self.config["reponse"].get("joindre_exemple_annonce", False):
            # Un bloc de code du texte de Sphinx est indenté ; il suit le paragraphe qui l'annonce par « : ».
            exemples = {i + 1 for i in choisis if blocs[i].endswith(":") and i + 1 < len(bruts)
                        and bruts[i + 1].startswith(" ")}
            choisis = sorted(set(choisis) | exemples)
        corps = "\n\n".join(blocs[i] for i in choisis) if choisis else (blocs[0] if blocs else "")
        return f"« {passage.titre} » ({passage.passage_id})\n{corps}"

    def _abstenir(self, classes: tuple[str, ...], couverture: float, similarite: float,
                  garde_fou: bool = False) -> ReponseInterne:
        return ReponseInterne(self.config["reponse"]["message_abstention"], (), True, garde_fou, classes, couverture,
                              similarite)

    def repondre(self, question: str, niveau: str) -> ReponseInterne:
        """Réponse citée, ou abstention ; `niveau` est un niveau_aide du contrat DemandeAide."""
        regles = self.config["reponse"]["niveaux"][niveau]
        resultats = self.index.rechercher(question, self.config["recherche"]["passages_retenus"])
        classes = tuple(r.passage.passage_id for r in resultats)
        couverture = resultats[0].couverture if resultats else 0.0
        similarite = resultats[0].similarite if resultats else 0.0
        if not resultats or couverture < self.seuil or similarite < self.seuil_sens:
            return self._abstenir(classes, couverture, similarite)
        termes = set(mots(question, self.config["normalisation"]))
        utilises = [r.passage for r in resultats[:regles["passages"]]]
        texte = "\n\n".join(self._extrait(p, termes, regles["paragraphes"]) for p in utilises)
        texte = _tronquer(texte, regles["caracteres_max"])
        if contient_protege(texte, self.protegees):
            return self._abstenir(classes, couverture, similarite, garde_fou=True)
        citations = tuple(CitationInterne(self.corpus.document, self.corpus.version, p.passage_id) for p in utilises)
        repli = None
        if self.redacteur is not None:
            try:
                redige = self.redacteur.rediger(question, niveau, utilises)
            except ModeleIndisponible:
                repli = "indisponible"
            else:
                if not contient_protege(redige, self.protegees):
                    return ReponseInterne(redige, citations, False, False, classes, couverture, similarite, "modele")
                repli = "garde_fou"
        return ReponseInterne(texte, citations, False, False, classes, couverture, similarite, "extrait", repli)
