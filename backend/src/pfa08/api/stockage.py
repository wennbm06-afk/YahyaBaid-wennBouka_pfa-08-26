"""Persistance du démonstrateur (recommandation R9 de l'expertise S4).

Deux implémentations du même contrat :
  * StockageMemoire   — tests unitaires et démonstration sans base ;
  * StockagePostgres  — PostgreSQL (sql/schema.sql), activé par la variable d'environnement PFA08_DSN.
Garanties de StockagePostgres :
  1. reprise : l'état de maîtrise est relu dans la base, il survit à un redémarrage de l'API ;
  2. idempotence : une requête rejouée avec le même requete_id renvoie le résultat déjà enregistré,
     sans nouvelle mise à jour (contrainte UNIQUE + lecture préalable) ;
  3. sérialisation : un verrou transactionnel par (apprenant, compétence) empêche deux soumissions
     simultanées de partir du même prior (pas de mise à jour perdue) ;
  4. historique : etat_maitrise est ajouté, jamais écrasé ;
  5. incidents (S8, B2, 16/12/2026) : un incident de correction est ajouté à incident_correction, horodaté par
     la base, sans aucune écriture dans interaction ni etat_maitrise.
"""
from __future__ import annotations

import json
import threading
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable

import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.knowledge_tracing.etat import MiseAJour
from pfa08.tuteur.banque import CLE_VERSION, charger_banque_demonstrateur
from pfa08.tuteur.incidents import IncidentCorrection

ESPACE_PSEUDO = uuid.UUID("6f1c2a52-6a0e-4f4c-9a39-08d1c0d2f3a1")


def uuid_apprenant(pseudonyme: str) -> uuid.UUID:
    return uuid.uuid5(ESPACE_PSEUDO, pseudonyme)


@dataclass
class Enregistrement:
    interaction_id: int
    correct: bool
    statut_execution: str
    competence_id: str
    maj: MiseAJour
    modele: str
    rejoue: bool = False        # vrai si la requête avait déjà été enregistrée (idempotence)


class StockageMemoire:
    def __init__(self):
        self._verrou = threading.Lock()
        self._prior: dict[tuple[str, str], float] = {}
        self._par_requete: dict[uuid.UUID, Enregistrement] = {}
        self._historique: dict[str, list[tuple[str, bool]]] = {}
        self._n = 0
        self._incidents: list[tuple[IncidentCorrection, str]] = []      # (incident, code soumis)

    def traiter(self, apprenant: str, exercice_id: str, competence: str, requete_id: uuid.UUID, reponse: str,
                correct: bool, statut: str, l0: float, calcul: Callable[[float], MiseAJour], modele: str) -> Enregistrement:
        with self._verrou:
            if requete_id in self._par_requete:
                e = self._par_requete[requete_id]
                return Enregistrement(**{**e.__dict__, "rejoue": True})
            maj = calcul(self._prior.get((apprenant, competence), l0))
            self._prior[(apprenant, competence)] = maj.l_prior_suivant
            self._n += 1
            e = Enregistrement(self._n, correct, statut, competence, maj, modele)
            self._par_requete[requete_id] = e
            self._historique.setdefault(apprenant, []).append((exercice_id, correct))
            return e

    def maitrises(self, apprenant: str) -> dict[str, float]:
        return {c: v for (a, c), v in self._prior.items() if a == apprenant}

    def historique(self, apprenant: str) -> list[tuple[str, bool]]:
        return list(self._historique.get(apprenant, []))

    def enregistrer_recommandation(self, apprenant: str, exercice_id: str, politique: str, score: float, justification: dict):
        pass

    def interaction_existante(self, requete_id: uuid.UUID) -> Enregistrement | None:
        with self._verrou:
            e = self._par_requete.get(requete_id)
            return None if e is None else Enregistrement(**{**e.__dict__, "rejoue": True})

    def reponses_incidents(self, requete_id: uuid.UUID) -> list[str]:
        with self._verrou:
            return [code for i, code in self._incidents if i.requete_id == requete_id]

    def enregistrer_incident(self, apprenant: str, exercice_id: str, competence: str, requete_id: uuid.UUID,
                             reponse: str, verdict: str, detail: str, version_correcteur: str) -> IncidentCorrection:
        with self._verrou:
            i = IncidentCorrection(len(self._incidents) + 1, requete_id, competence, verdict,
                                   datetime.now(timezone.utc), detail, version_correcteur)
            self._incidents.append((i, reponse))
            return i

    def incidents(self) -> list[IncidentCorrection]:
        """Incidents enregistrés, dans l'ordre (contrôle et tests ; pas de route publique)."""
        with self._verrou:
            return [i for i, _ in self._incidents]


class StockagePostgres:
    def __init__(self, dsn: str):
        import psycopg
        self.psycopg, self.dsn = psycopg, dsn

    def _cx(self):
        return self.psycopg.connect(self.dsn)

    # ---------- initialisation : schéma + référentiel + exercices (idempotente)
    def initialiser(self):
        comp = yaml.safe_load((RACINE_BACKEND / "domain_model/competences.yaml").read_text(encoding="utf-8"))
        prq = yaml.safe_load((RACINE_BACKEND / "domain_model/prerequis.yaml").read_text(encoding="utf-8"))
        # Toute la banque du démonstrateur (et non plus le seul échantillon v0) : la table interaction référence
        # exercice, une soumission sur un exercice absent de la table serait refusée (journal du 13/12/2026).
        banque = charger_banque_demonstrateur()
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute((RACINE_BACKEND / "sql/schema.sql").read_text(encoding="utf-8"))
            # S6 : une base créée en S5 garde l'ancienne contrainte (R0-R2) ; la migration, idempotente, la convertit.
            cur.execute((RACINE_BACKEND / "sql/migration_s6_politiques.sql").read_text(encoding="utf-8"))
            for c in comp["competences"]:
                cur.execute("INSERT INTO competence VALUES (%s,%s,%s,%s,%s) ON CONFLICT (competence_id) DO UPDATE "
                            "SET nom=EXCLUDED.nom, niveau=EXCLUDED.niveau, noyau=EXCLUDED.noyau, version_ref=EXCLUDED.version_ref",
                            (c["id"], c["nom"], c["niveau"], c["noyau"], comp["version"]))
            for a in prq["arcs"]:
                cur.execute("INSERT INTO prerequis VALUES (%s,%s,%s,%s,%s) ON CONFLICT (source, cible) DO UPDATE "
                            "SET type=EXCLUDED.type, statut=EXCLUDED.statut, justification=EXCLUDED.justification",
                            (a["source"], a["cible"], a["type"], a["statut"], a["justification"]))
            for e in banque:
                cur.execute("INSERT INTO exercice VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (exercice_id) DO NOTHING",
                            (e["id"], e["competence"], e["difficulte"], e["type"], e["enonce"], e["tests"], e["statut"], e[CLE_VERSION]))

    # ---------- interaction
    def _existant(self, cur, requete_id) -> Enregistrement | None:
        cur.execute("""SELECT i.interaction_id, i.correct, i.statut_execution, e.competence_id, e.p_predite,
                              e.l_posterior, e.l_prior_suivant, e.modele
                       FROM interaction i JOIN etat_maitrise e USING (interaction_id) WHERE i.requete_id = %s""",
                    (requete_id,))
        r = cur.fetchone()
        if r is None:
            return None
        return Enregistrement(r[0], r[1], r[2], r[3], MiseAJour(r[4], r[5], r[6]), r[7], rejoue=True)

    def traiter(self, apprenant: str, exercice_id: str, competence: str, requete_id: uuid.UUID, reponse: str,
                correct: bool, statut: str, l0: float, calcul: Callable[[float], MiseAJour], modele: str) -> Enregistrement:
        aid = uuid_apprenant(apprenant)
        try:
            with self._cx() as cx, cx.cursor() as cur:
                cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (f"{aid}:{competence}",))
                deja = self._existant(cur, requete_id)
                if deja:
                    return deja
                cur.execute("INSERT INTO apprenant (apprenant_id, pseudonyme) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                            (aid, apprenant))
                cur.execute("""SELECT l_prior_suivant FROM etat_maitrise
                               WHERE apprenant_id=%s AND competence_id=%s ORDER BY interaction_id DESC LIMIT 1""",
                            (aid, competence))
                r = cur.fetchone()
                maj = calcul(r[0] if r else l0)
                cur.execute("""INSERT INTO interaction (requete_id, apprenant_id, exercice_id, reponse, correct, statut_execution)
                               VALUES (%s,%s,%s,%s,%s,%s) RETURNING interaction_id""",
                            (requete_id, aid, exercice_id, reponse, correct, statut))
                iid = cur.fetchone()[0]
                cur.execute("INSERT INTO etat_maitrise VALUES (%s,%s,%s,%s,%s,%s,%s)",
                            (aid, competence, iid, maj.p_predite, maj.l_posterior, maj.l_prior_suivant, modele))
                return Enregistrement(iid, correct, statut, competence, maj, modele)
        except self.psycopg.errors.UniqueViolation:     # même requete_id envoyée en parallèle sur une autre compétence
            with self._cx() as cx, cx.cursor() as cur:
                return self._existant(cur, requete_id)

    def interaction_existante(self, requete_id: uuid.UUID) -> Enregistrement | None:
        with self._cx() as cx, cx.cursor() as cur:
            return self._existant(cur, requete_id)

    def reponses_incidents(self, requete_id: uuid.UUID) -> list[str]:
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute("SELECT reponse FROM incident_correction WHERE requete_id=%s ORDER BY incident_id", (requete_id,))
            return [r[0] for r in cur.fetchall()]

    def enregistrer_incident(self, apprenant: str, exercice_id: str, competence: str, requete_id: uuid.UUID,
                             reponse: str, verdict: str, detail: str, version_correcteur: str) -> IncidentCorrection:
        aid = uuid_apprenant(apprenant)
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute("INSERT INTO apprenant (apprenant_id, pseudonyme) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                        (aid, apprenant))
            cur.execute("""INSERT INTO incident_correction (requete_id, apprenant_id, exercice_id, reponse, verdict,
                                                              detail, version_correcteur)
                           VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING incident_id, horodatage""",
                        (requete_id, aid, exercice_id, reponse, verdict, detail, version_correcteur))
            iid, horodatage = cur.fetchone()
            return IncidentCorrection(iid, requete_id, competence, verdict, horodatage, detail, version_correcteur)

    def maitrises(self, apprenant: str) -> dict[str, float]:
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute("""SELECT DISTINCT ON (competence_id) competence_id, l_prior_suivant FROM etat_maitrise
                           WHERE apprenant_id=%s ORDER BY competence_id, interaction_id DESC""", (uuid_apprenant(apprenant),))
            return {c: float(v) for c, v in cur.fetchall()}

    def historique(self, apprenant: str) -> list[tuple[str, bool]]:
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute("SELECT exercice_id, correct FROM interaction WHERE apprenant_id=%s ORDER BY interaction_id",
                        (uuid_apprenant(apprenant),))
            return [(e, bool(c)) for e, c in cur.fetchall()]

    def enregistrer_recommandation(self, apprenant: str, exercice_id: str, politique: str, score: float, justification: dict):
        aid = uuid_apprenant(apprenant)
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute("INSERT INTO apprenant (apprenant_id, pseudonyme) VALUES (%s,%s) ON CONFLICT DO NOTHING", (aid, apprenant))
            cur.execute("INSERT INTO recommandation (apprenant_id, exercice_id, politique, score, justification) "
                        "VALUES (%s,%s,%s,%s,%s)", (aid, exercice_id, politique, score, json.dumps(justification)))
