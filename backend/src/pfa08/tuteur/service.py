"""Service du tuteur : réponse -> correction isolée -> mise à jour BKT persistée -> recommandation.

Rôle : la logique métier que l'API exécutait jusqu'ici dans ses routes (api/app.py jusqu'au 11/12/2026).
Les routes HTTP (api/routes/) ne font plus que valider la requête, appeler ce service et mettre en forme
la réponse ; ce module n'importe rien de api/ ni de FastAPI.
Contenu : Tuteur (soumettre, etat, recommander, recommander_objectif depuis le 13/12/2026 ; vues publiques
du référentiel et des exercices, étape 3),
LimitesBacASable, ExerciceInconnu, CompetenceInconnue, les protocoles Stockage et EnregistrementInteraction
(contrat attendu de api/stockage.py), et charger_tuteur (lecture des fichiers).
Jalons : S5 (démonstrateur, persistance), S6 (noms de politiques P0-P2) ; découpage de l'étape 2 de la
construction de l'application (journal du 11/12/2026), à comportement identique.

Configuration : K_ref, c'est-à-dire les a priori Python de S5 lus dans configs/recommandation.yaml
(bkt_apriori), sans règle de preuve. Passer à une autre configuration de S6 est une décision de l'encadrant
(rapport n° 6, §9, question 2), pas un choix de ce module.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any, Callable, Protocol

import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.domain_model.graph import Referentiel, charger_referentiel
from pfa08.domain_model.sandbox import executer
from pfa08.knowledge_tracing.bkt import ParametresBKT
from pfa08.knowledge_tracing.etat import MiseAJour, mettre_a_jour
from pfa08.recommendation.politiques import Contexte, Exercice, Recommandation, Recommandeur
from pfa08.tuteur.banque import charger_banque_demonstrateur
from pfa08.tuteur.catalogue import referentiel_public, vue_publique_exercice
from pfa08.tuteur.objectif import ParametresObjectif, RecommandationObjectif, recommander_vers_objectif

# Fichiers lus par le démonstrateur, relatifs à backend/ (pfa08.chemins).
FICHIER_CONFIGURATION = "configs/recommandation.yaml"
FICHIER_DEMONSTRATEUR = "configs/demonstrateur.yaml"      # API, bac à sable (étape 3), fichiers de la banque
DOSSIER_REFERENTIEL = "domain_model"
# Identifiant du modèle de suivi enregistré avec chaque état de maîtrise (colonne modele de la base).
MODELE = "bkt-v1-apriori"


class ExerciceInconnu(LookupError):
    """L'identifiant d'exercice soumis n'existe pas dans la banque du démonstrateur."""


class CompetenceInconnue(LookupError):
    """L'identifiant de compétence demandé n'existe pas dans le référentiel."""


@dataclass(frozen=True)
class LimitesBacASable:
    """Limites de l'exécution isolée d'une soumission (section bac_a_sable de configs/demonstrateur.yaml).

    delai_s : temps réel maximal (s) ; cpu_s : temps processeur maximal (s, Linux) ;
    memoire_mo : mémoire maximale (Mo, Linux). Sous Windows, seul le délai s'applique (sandbox.py).
    """

    delai_s: float
    cpu_s: int
    memoire_mo: int


class EnregistrementInteraction(Protocol):
    """Résultat d'une interaction traitée par le stockage (api.stockage.Enregistrement le satisfait)."""

    interaction_id: int
    correct: bool
    statut_execution: str
    competence_id: str
    maj: MiseAJour
    modele: str


class Stockage(Protocol):
    """Contrat de persistance attendu par le tuteur (StockageMemoire et StockagePostgres le satisfont).

    Défini ici, et non importé de api/, pour que la logique métier ne dépende pas de la couche web :
    le typage est structurel (aucun héritage requis).
    """

    def traiter(self, apprenant: str, exercice_id: str, competence: str, requete_id: uuid.UUID, reponse: str,
                correct: bool, statut: str, l0: float, calcul: Callable[[float], MiseAJour],
                modele: str) -> EnregistrementInteraction:
        """Applique calcul au prior courant (L0 si la compétence n'a jamais été vue) et l'enregistre."""
        ...

    def maitrises(self, apprenant: str) -> dict[str, float]:
        """Prior courant de chaque compétence déjà observée pour cet apprenant."""
        ...

    def historique(self, apprenant: str) -> list[tuple[str, bool]]:
        """Suite chronologique des (exercice_id, correct) de l'apprenant."""
        ...

    def enregistrer_recommandation(self, apprenant: str, exercice_id: str, politique: str, score: float,
                                   justification: dict) -> None:
        """Garde la trace d'une recommandation émise (sans effet en mémoire)."""
        ...


class Tuteur:
    """Assemble correction isolée, suivi BKT et recommandation autour d'un stockage.

    Paramètres :
        stockage : persistance des états de maîtrise et de l'historique (contrat Stockage).
        configuration : contenu de configs/recommandation.yaml (bkt_apriori, mode_graphe_demonstrateur,
            paramètres des politiques).
        exercices : banque du démonstrateur, indexée par identifiant ; chaque exercice garde ses tests,
            qui ne servent qu'à la correction et ne doivent jamais être renvoyés à l'apprenant.
        referentiel : compétences et graphe de prérequis.
        limites : limites du bac à sable pour la correction des soumissions.
        parametres_objectif : section objectif de configs/demonstrateur.yaml (chemin, nombre de prérequis proposés).
    """

    def __init__(self, stockage: Stockage, configuration: dict[str, Any], exercices: dict[str, dict[str, Any]],
                 referentiel: Referentiel, limites: LimitesBacASable,
                 parametres_objectif: ParametresObjectif) -> None:
        self.stockage = stockage
        self.limites = limites
        self.parametres_objectif = parametres_objectif
        self.configuration = configuration
        self.exercices = exercices
        self.referentiel = referentiel
        # A priori Python : aucun paramètre ASSISTments transféré (expertise S1 §2.2).
        self.parametres = ParametresBKT(**configuration["bkt_apriori"])
        self.recommandeur = Recommandeur(
            referentiel, [Exercice(e["id"], e["competence"], e["difficulte"]) for e in exercices.values()],
            configuration)

    @property
    def nombre_exercices(self) -> int:
        """Nombre d'exercices de la banque du démonstrateur."""
        return len(self.exercices)

    def soumettre(self, apprenant_id: str, exercice_id: str, code: str,
                  requete_id: uuid.UUID | None = None) -> EnregistrementInteraction:
        """Corrige le code de l'apprenant puis met à jour et enregistre sa maîtrise de la compétence.

        Paramètres : apprenant_id (pseudonyme), exercice_id, code soumis, requete_id (clé d'idempotence ;
            une requête rejouée avec la même clé renvoie l'enregistrement déjà fait, sans nouvelle mise à jour).
        Renvoie : l'enregistrement du stockage (correction, statut d'exécution, mise à jour BKT).
        Lève : ExerciceInconnu si l'exercice n'existe pas (avant toute exécution ou écriture).
        """
        exercice = self.exercices.get(exercice_id)
        if exercice is None:
            raise ExerciceInconnu(exercice_id)
        # Correction isolée (aucun état lu ni écrit), avec les limites fixées en configuration.
        resultat = executer(code, exercice["tests"], timeout_s=self.limites.delai_s, cpu_s=self.limites.cpu_s,
                            mem_mo=self.limites.memoire_mo)
        correct = resultat.reussi
        # Mise à jour BKT (knowledge_tracing/etat.py, même convention que bkt.py) :
        #   p_t = L^- (1 - S) + (1 - L^-) G                     calculée AVANT d'utiliser la réponse
        #   L^+ = L^- (1 - S) / p_t  si correct,  L^- S / (L^- S + (1 - L^-)(1 - G))  sinon
        #   L_{t+1}^- = L^+ + (1 - L^+) T                        transition, sans oubli
        # Le stockage fournit L^- (sous verrou en PostgreSQL) : le calcul lui est passé en fonction.
        return self.stockage.traiter(
            apprenant_id, exercice["id"], exercice["competence"], requete_id or uuid.uuid4(), code, correct,
            resultat.statut, self.parametres.L0, lambda prior: mettre_a_jour(prior, correct, self.parametres),
            MODELE)

    def etat(self, apprenant_id: str) -> dict[str, Any]:
        """Estimation BKT par compétence observée, historique et décision du tuteur.

        Renvoie : {"maitrise": {competence: prior}, "historique": [(exercice_id, correct), ...],
        "declarees_maitrisees": [competence, ...]} ; une compétence jamais observée n'apparaît pas dans
        "maitrise". La décision vient de la règle du recommandeur (B1, 16/12/2026), pour que l'interface ne
        la recalcule pas elle-même : elle diffère du seuil seul dès qu'une règle de preuve est configurée.
        """
        return {"maitrise": self.stockage.maitrises(apprenant_id),
                "historique": self.stockage.historique(apprenant_id),
                "declarees_maitrisees": self.declarees_maitrisees(apprenant_id)}

    def declarees_maitrisees(self, apprenant_id: str) -> list[str]:
        """Compétences que le tuteur déclare maîtrisées (règle du recommandeur, valeurs exactes), triées."""
        return sorted(self.recommandeur.maitrisees(self._contexte(apprenant_id)))

    def recommander(self, apprenant_id: str, politique: str, enregistrer: bool = True) -> Recommandation:
        """Choisit l'exercice suivant avec la politique demandée (P0, P1 ou P2) et, par défaut, l'enregistre.

        enregistrer=False sert à l'aperçu (écran de progression, journal du 12/12/2026) : même calcul, mais
        rien n'est écrit, pour qu'afficher sa progression n'ajoute pas une recommandation à l'historique.
        Le calcul n'a pas d'autre effet de bord : P0 recrée son générateur à chaque appel (même graine).

        Hypothèses : une compétence jamais observée vaut L0 (a priori de K_ref) ; le graphe est lu en mode
        « livré » (configs/recommandation.yaml : seuls les arcs obligatoires validés bloquent). Le nom de
        politique est validé en amont (contrats.NomPolitique).
        Renvoie : la recommandation du moteur (statut, exercice ou None, score, justification).
        """
        recommandation = self.recommandeur.recommander(self._contexte(apprenant_id), politique)
        if enregistrer and recommandation.exercice:
            self.stockage.enregistrer_recommandation(apprenant_id, recommandation.exercice.id, politique,
                                                     recommandation.score or 0.0, recommandation.justification)
        return recommandation

    def recommander_objectif(self, apprenant_id: str, objectif: str, politique: str,
                             enregistrer: bool = True) -> RecommandationObjectif:
        """Recommande un exercice de l'objectif choisi par l'apprenant et propose les prérequis à consolider.

        Même contexte et mêmes hypothèses que recommander ; le calcul est dans tuteur/objectif.py. La
        justification enregistrée porte en plus la clé "objectif", pour distinguer dans l'historique une
        recommandation faite vers un objectif d'une recommandation libre.
        Lève : CompetenceInconnue si l'objectif n'existe pas ; ObjectifHorsNoyau s'il n'est pas dans le noyau.
        """
        if objectif not in self.referentiel.competences:
            raise CompetenceInconnue(objectif)
        resultat = recommander_vers_objectif(self.recommandeur, self.referentiel, self.configuration,
                                             self._contexte(apprenant_id), objectif, politique,
                                             self.parametres_objectif)
        rec = resultat.recommandation
        if enregistrer and rec.exercice:
            self.stockage.enregistrer_recommandation(apprenant_id, rec.exercice.id, politique, rec.score or 0.0,
                                                     rec.justification | {"objectif": objectif})
        return resultat

    def _contexte(self, apprenant_id: str) -> Contexte:
        """Contexte du moteur : maîtrises (L0 pour une compétence jamais observée), historique, mode du graphe."""
        maitrise = ({c: self.parametres.L0 for c in self.referentiel.competences}
                    | self.stockage.maitrises(apprenant_id))
        return Contexte(maitrise, self.stockage.historique(apprenant_id),
                        self.configuration["mode_graphe_demonstrateur"])

    def referentiel_public(self) -> dict[str, Any]:
        """Compétences, prérequis, seuil de maîtrise et L0, pour l'écran de progression (tuteur/catalogue.py)."""
        return referentiel_public(self.referentiel, self.configuration["mode_graphe_demonstrateur"],
                                  self.configuration["seuil_maitrise"], self.parametres.L0)

    def exercice_public(self, exercice_id: str) -> dict[str, Any]:
        """Énoncé et métadonnées d'un exercice, SANS tests ni solution.

        Lève : ExerciceInconnu si l'identifiant n'existe pas.
        """
        exercice = self.exercices.get(exercice_id)
        if exercice is None:
            raise ExerciceInconnu(exercice_id)
        return vue_publique_exercice(exercice)

    def exercices_publics(self, competence: str | None = None) -> list[dict[str, Any]]:
        """Exercices de la banque (tous, ou ceux d'une compétence), SANS tests ni solution.

        Paramètre : competence, identifiant du référentiel (C01…C20) ou None pour tous.
        Renvoie : liste dans l'ordre de la banque ; vide si la compétence existe sans exercice.
        Lève : CompetenceInconnue si la compétence n'existe pas dans le référentiel.
        """
        if competence is not None and competence not in self.referentiel.competences:
            raise CompetenceInconnue(competence)
        return [vue_publique_exercice(e) for e in self.exercices.values()
                if competence is None or e["competence"] == competence]


def charger_tuteur(stockage: Stockage) -> Tuteur:
    """Construit le tuteur du démonstrateur à partir des fichiers de backend/ (configuration K_ref).

    Paramètre : stockage, déjà initialisé (schéma créé pour PostgreSQL).
    Renvoie : un Tuteur prêt à servir les routes de l'API.
    """
    configuration = yaml.safe_load((RACINE_BACKEND / FICHIER_CONFIGURATION).read_text(encoding="utf-8"))
    demonstrateur = yaml.safe_load((RACINE_BACKEND / FICHIER_DEMONSTRATEUR).read_text(encoding="utf-8"))
    banque = charger_banque_demonstrateur()  # réunion des fichiers listés dans demonstrateur.yaml (13/12/2026)
    exercices = {e["id"]: e for e in banque}
    objectif = demonstrateur["objectif"]
    return Tuteur(stockage, configuration, exercices, charger_referentiel(RACINE_BACKEND / DOSSIER_REFERENTIEL),
                  LimitesBacASable(**demonstrateur["bac_a_sable"]),
                  ParametresObjectif(tuple(objectif["types_arcs_chemin"]), int(objectif["nb_prerequis_proposes"])))
