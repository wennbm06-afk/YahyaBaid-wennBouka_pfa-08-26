"""Service du tuteur : réponse -> correction avec isolation par processus -> mise à jour BKT persistée -> recommandation.

Rôle : la logique métier que l'API exécutait jusqu'ici dans ses routes (api/app.py jusqu'au 11/12/2026).
Les routes HTTP (api/routes/) ne font plus que valider la requête, appeler ce service et mettre en forme
la réponse ; ce module n'importe rien de api/ ni de FastAPI.
Contenu : Tuteur (soumettre, etat, recommander, recommander_objectif depuis le 13/12/2026 ; vues publiques
du référentiel et des exercices, étape 3),
LimitesBacASable, ExerciceInconnu, CompetenceInconnue et charger_tuteur (corps dans tuteur/chargement.py) ; les protocoles Stockage et
EnregistrementInteraction sont dans tuteur/contrat_stockage.py depuis le 16/12/2026 (réexportés ici).
Jalons : S5 (démonstrateur, persistance), S6 (noms de politiques P0-P2) ; découpage de l'étape 2 de la
construction de l'application (journal du 11/12/2026), à comportement identique.

S8, B2 (16/12/2026) : une soumission dont le verdict ne porte pas sur l'apprenant (erreur du correcteur,
incident technique) ne met pas l'estimation BKT à jour ; elle est enregistrée comme incident (tuteur/incidents.py).
S8, B3 (17/12/2026) : chaque état est versionné (tuteur/version_etat.py) ; emettre_recommandation sert
POST /recommandations, idempotent par identifiant d'émission (tuteur/emission.py).

Configuration : K_ref, c'est-à-dire les a priori Python de S5 lus dans configs/recommandation.yaml
(bkt_apriori), sans règle de preuve. Passer à une autre configuration de S6 est une décision de l'encadrant
(rapport n° 6, §9, question 2), pas un choix de ce module.
S8, B4 (17/12/2026) : le correctif (a) peut être passé en paramètre (regle), comme garde-fou configurable
(expertise S6, Q1) ; le démonstrateur ne le passe pas et reste sur K_ref.
"""
from __future__ import annotations

import uuid
from typing import Any, Callable

from pfa08.domain_model.graph import Referentiel
from pfa08.domain_model.sandbox import VERSION_CORRECTEUR, executer
from pfa08.domain_model.sandbox_conteneur import executer_conteneur
from pfa08.knowledge_tracing.bkt import ParametresBKT
from pfa08.knowledge_tracing.etat import mettre_a_jour
from pfa08.knowledge_tracing.regle_maitrise import RegleMaitrise
from pfa08.recommendation.politiques import Contexte, Exercice, Recommandation, Recommandeur
from pfa08.tuteur.contrat_stockage import EnregistrementInteraction, Stockage
from pfa08.tuteur.emission import LigneRecommandation, demande
from pfa08.tuteur.incidents import IncidentCorrection, controler_rejeu
from pfa08.tuteur.catalogue import referentiel_public, vue_publique_exercice
from pfa08.tuteur.objectif import ParametresObjectif, RecommandationObjectif, recommander_vers_objectif
from pfa08.tuteur import parcours
from pfa08.tuteur.version_etat import VersionEtat, empreinte_bkt
from pfa08.tuteur.limites_bac_a_sable import LimitesBacASable  # noqa: F401 (réexportée)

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


class Tuteur:
    """Assemble correction avec isolation par processus, suivi BKT et recommandation autour d'un stockage.

    Paramètres :
        stockage : persistance des états de maîtrise et de l'historique (contrat Stockage).
        configuration : contenu de configs/recommandation.yaml (bkt_apriori, mode_graphe_demonstrateur,
            paramètres des politiques).
        exercices : banque du démonstrateur, indexée par identifiant ; chaque exercice garde ses tests,
            qui ne servent qu'à la correction et ne doivent jamais être renvoyés à l'apprenant.
        referentiel : compétences et graphe de prérequis.
        limites : limites du bac à sable pour la correction des soumissions.
        parametres_objectif : section objectif de configs/demonstrateur.yaml (chemin, nombre de prérequis proposés).
        regle : décision « maîtrisée » ; None = seuil seul (K_ref, démonstrateur) ; RegleMaitrise avec preuve
            difficile = correctif (a) de S6, testé en B4 (la probabilité BKT n'en dépend pas).
    """

    def __init__(self, stockage: Stockage, configuration: dict[str, Any], exercices: dict[str, dict[str, Any]],
                 referentiel: Referentiel, limites: LimitesBacASable,
                 parametres_objectif: ParametresObjectif, regle: RegleMaitrise | None = None) -> None:
        self.stockage = stockage
        self.limites = limites
        self.parametres_objectif = parametres_objectif
        self.configuration = configuration
        self.exercices = exercices
        # VAR-1 : variantes servies après une correction ; absentes de self.exercices, donc jamais recommandées.
        self.variantes: dict[str, dict[str, Any]] = {}
        # PARCOURS-1 : finir la compétence commencée (tuteur/parcours.py) ; activé par demonstrateur.yaml. Les
        # corrections vues (CORR-1) sont fournies par l'API : apprenant -> identifiants.
        self.parcours_actif = False
        self.reponses_max = 0       # HISTO-1 : fixé par chargement.py (historique.reponses_max)
        self.corrections_vues: Callable[[str], set[str]] = lambda apprenant_id: set()
        self.referentiel = referentiel
        # A priori Python : aucun paramètre ASSISTments transféré (expertise S1 §2.2).
        self.parametres = ParametresBKT(**configuration["bkt_apriori"])
        # Empreinte de la configuration de suivi, enregistrée avec chaque état (B3).
        self.config_bkt = empreinte_bkt(MODELE, configuration["bkt_apriori"])
        self.recommandeur = Recommandeur(
            referentiel, [Exercice(e["id"], e["competence"], e["difficulte"]) for e in exercices.values()],
            configuration, regle=regle)

    @property
    def nombre_exercices(self) -> int:
        """Nombre d'exercices de la banque du démonstrateur."""
        return len(self.exercices)

    def soumettre(self, apprenant_id: str, exercice_id: str, code: str,
                  requete_id: uuid.UUID | None = None) -> EnregistrementInteraction | IncidentCorrection:
        """Corrige le code de l'apprenant puis, si le verdict porte sur sa réponse, met à jour sa maîtrise.

        Paramètres : apprenant_id (pseudonyme), exercice_id, code soumis, requete_id (clé d'idempotence ;
            une requête déjà comptée renvoie l'enregistrement fait, sans nouvelle correction ni mise à jour).
        Renvoie : l'enregistrement du stockage (verdict pédagogique : correction, statut, mise à jour BKT), ou
            l'incident enregistré (erreur du correcteur, incident technique : aucune mise à jour BKT).
        Lève : ExerciceInconnu si l'exercice n'existe pas (avant toute exécution ou écriture) ;
            RejeuNonConforme si la requête a déjà un incident avec un autre code.
        """
        exercice = self.trouver(exercice_id)
        if exercice is None:
            raise ExerciceInconnu(exercice_id)
        requete_id = requete_id or uuid.uuid4()
        deja = self.stockage.interaction_existante(requete_id)
        if deja is not None:
            return deja
        controler_rejeu(requete_id, code, self.stockage.reponses_incidents(requete_id))
        resultat = self._executer(exercice, code)
        if not resultat.pedagogique:
            return self.stockage.enregistrer_incident(
                apprenant_id, exercice["id"], exercice["competence"], requete_id, code, resultat.verdict,
                resultat.detail, VERSION_CORRECTEUR)
        correct = resultat.reussi
        version = VersionEtat(requete_id, self.config_bkt, resultat.verdict, VERSION_CORRECTEUR)
        # Mise à jour BKT (knowledge_tracing/etat.py, même convention que bkt.py) :
        #   p_t = L^- (1 - S) + (1 - L^-) G                     calculée AVANT d'utiliser la réponse
        #   L^+ = L^- (1 - S) / p_t  si correct,  L^- S / (L^- S + (1 - L^-)(1 - G))  sinon
        #   L_{t+1}^- = L^+ + (1 - L^+) T                        transition, sans oubli
        # Le stockage fournit L^- (sous verrou en PostgreSQL) : le calcul lui est passé en fonction.
        return self.stockage.traiter(
            apprenant_id, exercice["id"], exercice["competence"], requete_id, code, correct,
            resultat.statut, self.parametres.L0, lambda prior: mettre_a_jour(prior, correct, self.parametres),
            MODELE, version)

    def _executer(self, exercice: dict[str, Any], code: str):
        """Correction isolée (aucun état lu ni écrit). Limite pédagogique : celle de l'exercice s'il en déclare
        une (clé limite_temps_s), sinon celle de la configuration. Extrait de soumettre (CORR-1), inchangé."""
        limites = {"timeout_s": float(exercice.get("limite_temps_s", self.limites.limite_temps_s)),
                   "cpu_s": self.limites.cpu_s, "mem_mo": self.limites.memoire_mo,
                   "marge_s": self.limites.marge_technique_s}
        if self.limites.moteur == "conteneur":           # E8.2 : même contrat, conteneur jetable
            return executer_conteneur(code, exercice["tests"], self.limites.conteneur, **limites)
        return executer(code, exercice["tests"], **limites)

    def essayer(self, exercice_id: str, code: str):
        """Corrige le code SANS rien enregistrer ni mettre à jour (CORR-1 : essai après la correction vue).

        Renvoie : le ResultatExecution du bac à sable. Lève : ExerciceInconnu.
        """
        exercice = self.trouver(exercice_id)
        if exercice is None:
            raise ExerciceInconnu(exercice_id)
        return self._executer(exercice, code)

    def trouver(self, exercice_id: str) -> dict[str, Any] | None:
        """Exercice de la banque ou variante (VAR-1) ; None si l'identifiant est inconnu."""
        return self.exercices.get(exercice_id) or self.variantes.get(exercice_id)

    def etat(self, apprenant_id: str) -> dict[str, Any]:
        """Estimation BKT par compétence observée, historique et décision du tuteur.

        Renvoie : {"maitrise": {competence: prior}, "historique": [(exercice_id, correct), ...],
        "declarees_maitrisees": [competence, ...], "avancement": {competence: {"valides", "total"}}} (PARCOURS-1 :
        exercices de la banque réussis, eux ou une variante) ; une compétence jamais observée n'apparaît pas dans
        "maitrise". La décision vient de la règle du recommandeur (B1, 16/12/2026), pour que l'interface ne
        la recalcule pas elle-même : elle diffère du seuil seul dès qu'une règle de preuve est configurée.
        """
        historique = self.stockage.historique(apprenant_id)
        return {"maitrise": self.stockage.maitrises(apprenant_id), "historique": historique,
                "declarees_maitrisees": self.declarees_maitrisees(apprenant_id),
                "avancement": parcours.avancement(self.exercices, parcours.exercices_valides(historique, self.trouver))}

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
        PARCOURS-1 : si activé, un exercice non validé de la compétence en cours passe d'abord (tuteur/parcours.py).
        Renvoie : la recommandation du moteur (statut, exercice ou None, score, justification).
        """
        contexte = self._contexte(apprenant_id)
        epuises = parcours.exercices_epuises(self.exercices, self.variantes, self.corrections_vues(apprenant_id))
        recommandation = (self.parcours_actif and parcours.recommander_dans_competence(
            self.recommandeur, contexte, politique, contexte.historique, self.trouver, epuises)
        ) or self.recommandeur.recommander(contexte, politique)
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

    def emettre_recommandation(self, emission_id: uuid.UUID, apprenant_id: str, politique: str, objectif: str | None,
                               mettre_en_forme: Callable[[Any], dict[str, Any]]) -> tuple[dict[str, Any], bool]:
        """Recommandation émise une seule fois par identifiant (POST /recommandations, B3).

        Paramètres : emission_id (choisi par le client), apprenant, politique, objectif (None : le tuteur choisit),
            mettre_en_forme (fourni par la route : résultat du moteur -> corps de réponse, gardé tel quel).
        Renvoie : (réponse, rejouée) ; rejouée = vrai si l'émission était déjà connue (rien recalculé ni écrit).
        Lève : EmissionNonConforme (identifiant déjà servi pour une autre demande) ; CompetenceInconnue et
            ObjectifHorsNoyau comme recommander_objectif (rien n'est alors écrit).
        """
        def calcul() -> tuple[dict[str, Any], LigneRecommandation | None]:
            if objectif is None:
                resultat = self.recommander(apprenant_id, politique, enregistrer=False)
                rec, justification = resultat, resultat.justification
            else:
                resultat = self.recommander_objectif(apprenant_id, objectif, politique, enregistrer=False)
                rec = resultat.recommandation
                justification = rec.justification | {"objectif": objectif}
            ligne = (LigneRecommandation(rec.exercice.id, politique, rec.score or 0.0, justification)
                     if rec.exercice else None)
            return mettre_en_forme(resultat), ligne

        return self.stockage.emettre(emission_id, apprenant_id, demande(apprenant_id, politique, objectif), calcul)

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
        exercice = self.trouver(exercice_id)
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


def charger_tuteur(stockage: Stockage, regle: RegleMaitrise | None = None) -> Tuteur:
    """Tuteur du démonstrateur (K_ref) ; corps dans tuteur/chargement.py depuis PARCOURS-1 (fichier sous 300 lignes).

    Gardée ici pour les imports existants ; import différé, chargement.py important Tuteur de ce module.
    """
    from pfa08.tuteur.chargement import charger_tuteur as charger
    return charger(stockage, regle)
