"""Service du tuteur : réponse -> correction isolée -> mise à jour BKT persistée -> recommandation.

Rôle : la logique métier que l'API exécutait jusqu'ici dans ses routes (api/app.py jusqu'au 11/12/2026).
Les routes HTTP (api/routes/) ne font plus que valider la requête, appeler ce service et mettre en forme
la réponse ; ce module n'importe rien de api/ ni de FastAPI.
Contenu : Tuteur (soumettre, etat, recommander), ExerciceInconnu, les protocoles Stockage et
EnregistrementInteraction (contrat attendu de api/stockage.py), et charger_tuteur (lecture des fichiers).
Jalons : S5 (démonstrateur, persistance), S6 (noms de politiques P0-P2) ; découpage de l'étape 2 de la
construction de l'application (journal du 11/12/2026), à comportement identique.

Configuration : K_ref, c'est-à-dire les a priori Python de S5 lus dans configs/recommandation.yaml
(bkt_apriori), sans règle de preuve. Passer à une autre configuration de S6 est une décision de l'encadrant
(rapport n° 6, §9, question 2), pas un choix de ce module.
"""
from __future__ import annotations

import uuid
from typing import Any, Callable, Protocol

import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.domain_model.graph import Referentiel, charger_referentiel
from pfa08.domain_model.sandbox import executer
from pfa08.knowledge_tracing.bkt import ParametresBKT
from pfa08.knowledge_tracing.etat import MiseAJour, mettre_a_jour
from pfa08.recommendation.politiques import Contexte, Exercice, Recommandation, Recommandeur

# Fichiers lus par le démonstrateur, relatifs à backend/ (pfa08.chemins).
FICHIER_CONFIGURATION = "configs/recommandation.yaml"
FICHIER_EXERCICES = "domain_model/exercises/echantillon_v0.yaml"
DOSSIER_REFERENTIEL = "domain_model"
# Identifiant du modèle de suivi enregistré avec chaque état de maîtrise (colonne modele de la base).
MODELE = "bkt-v1-apriori"


class ExerciceInconnu(LookupError):
    """L'identifiant d'exercice soumis n'existe pas dans la banque du démonstrateur."""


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
    """

    def __init__(self, stockage: Stockage, configuration: dict[str, Any], exercices: dict[str, dict[str, Any]],
                 referentiel: Referentiel) -> None:
        self.stockage = stockage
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
        resultat = executer(code, exercice["tests"])      # correction isolée : aucun état lu ni écrit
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
        """Maîtrise par compétence observée et historique de l'apprenant.

        Renvoie : {"maitrise": {competence: prior}, "historique": [(exercice_id, correct), ...]} ; une
        compétence jamais observée n'apparaît pas dans "maitrise".
        """
        return {"maitrise": self.stockage.maitrises(apprenant_id),
                "historique": self.stockage.historique(apprenant_id)}

    def recommander(self, apprenant_id: str, politique: str) -> Recommandation:
        """Choisit l'exercice suivant avec la politique demandée (P0, P1 ou P2) et l'enregistre.

        Hypothèses : une compétence jamais observée vaut L0 (a priori de K_ref) ; le graphe est lu en mode
        « livré » (configs/recommandation.yaml : seuls les arcs obligatoires validés bloquent). Le nom de
        politique est validé en amont (contrats.NomPolitique).
        Renvoie : la recommandation du moteur (statut, exercice ou None, score, justification).
        """
        maitrise = ({c: self.parametres.L0 for c in self.referentiel.competences}
                    | self.stockage.maitrises(apprenant_id))
        contexte = Contexte(maitrise, self.stockage.historique(apprenant_id),
                            self.configuration["mode_graphe_demonstrateur"])
        recommandation = self.recommandeur.recommander(contexte, politique)
        if recommandation.exercice:
            self.stockage.enregistrer_recommandation(apprenant_id, recommandation.exercice.id, politique,
                                                     recommandation.score or 0.0, recommandation.justification)
        return recommandation


def charger_tuteur(stockage: Stockage) -> Tuteur:
    """Construit le tuteur du démonstrateur à partir des fichiers de backend/ (configuration K_ref).

    Paramètre : stockage, déjà initialisé (schéma créé pour PostgreSQL).
    Renvoie : un Tuteur prêt à servir les routes de l'API.
    """
    configuration = yaml.safe_load((RACINE_BACKEND / FICHIER_CONFIGURATION).read_text(encoding="utf-8"))
    banque = yaml.safe_load((RACINE_BACKEND / FICHIER_EXERCICES).read_text(encoding="utf-8"))["exercices"]
    exercices = {e["id"]: e for e in banque}
    return Tuteur(stockage, configuration, exercices, charger_referentiel(RACINE_BACKEND / DOSSIER_REFERENTIEL))
