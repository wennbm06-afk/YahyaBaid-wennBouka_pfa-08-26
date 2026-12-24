"""Stockage PostgreSQL du démonstrateur (sql/schema.sql), activé par la variable d'environnement PFA08_DSN.

Garanties :
  1. reprise : l'état de maîtrise est relu dans la base, il survit à un redémarrage de l'API ;
  2. idempotence : une requête rejouée avec le même requete_id renvoie le résultat déjà enregistré,
     sans nouvelle mise à jour (contrainte UNIQUE + lecture préalable) ;
  3. sérialisation : un verrou transactionnel par (apprenant, compétence) empêche deux soumissions
     simultanées de partir du même prior (pas de mise à jour perdue) ;
  4. historique : etat_maitrise est ajouté, jamais écrasé ;
  5. incidents (S8, B2, 16/12/2026) : un incident de correction est ajouté à incident_correction, horodaté par
     la base, sans aucune écriture dans interaction ni etat_maitrise ;
  6. versions (S8, B3, 17/12/2026) : chaque ligne de etat_maitrise porte requete_id, empreinte de la configuration
     BKT, verdict et version du correcteur, écrits dans la même transaction que l'interaction ;
  7. émissions (B3) : une recommandation émise par POST /recommandations est écrite avec sa réponse dans une seule
     transaction, sous verrou de son identifiant ; la même émission renvoie la réponse gardée.
HISTO-1 (23/12/2026) : reponses_passees relit la table interaction (lecture seule, aucun changement du schéma) ;
HISTO-2 : incidents_passes relit incident_correction de la même façon.
Séparé de stockage.py le 17/12/2026 (S8, étape B3).
"""
from __future__ import annotations

import json
import uuid
from typing import Any, Callable

import yaml

from pfa08.api.stockage_commun import Enregistrement, uuid_apprenant
from pfa08.chemins import RACINE_BACKEND
from pfa08.knowledge_tracing.etat import MiseAJour
from pfa08.tuteur.banque import CLE_VERSION, charger_banque_demonstrateur
from pfa08.tuteur.variantes import charger_variantes_demonstrateur
from pfa08.tuteur.emission import LigneRecommandation, controler_emission
from pfa08.tuteur.historique import ReponsePassee
from pfa08.tuteur.incidents import IncidentCorrection
from pfa08.tuteur.version_etat import VersionEtat


class StockagePostgres:
    """Stockage PostgreSQL (sql/schema.sql et migrations) : garanties 1 à 7 de l'en-tête de ce module."""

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
            # S8, B3 : colonnes de version de etat_maitrise (ajout seul, idempotent).
            cur.execute((RACINE_BACKEND / "sql/migration_s8_versions.sql").read_text(encoding="utf-8"))
            # UI-1 (22/12/2026) : comptes et sessions des apprenants (ajout seul, idempotent).
            cur.execute((RACINE_BACKEND / "sql/migration_comptes.sql").read_text(encoding="utf-8"))
            # SESSIONS-1 (23/12/2026) : appareil et dernière activité des sessions (ajout seul, idempotent).
            cur.execute((RACINE_BACKEND / "sql/migration_sessions.sql").read_text(encoding="utf-8"))
            # CORR-1 (22/12/2026) : corrections vues, table ajoutée seule.
            cur.execute((RACINE_BACKEND / "sql/migration_corrections.sql").read_text(encoding="utf-8"))
            for c in comp["competences"]:
                cur.execute("INSERT INTO competence VALUES (%s,%s,%s,%s,%s) ON CONFLICT (competence_id) DO UPDATE "
                            "SET nom=EXCLUDED.nom, niveau=EXCLUDED.niveau, noyau=EXCLUDED.noyau, version_ref=EXCLUDED.version_ref",
                            (c["id"], c["nom"], c["niveau"], c["noyau"], comp["version"]))
            for a in prq["arcs"]:
                cur.execute("INSERT INTO prerequis VALUES (%s,%s,%s,%s,%s) ON CONFLICT (source, cible) DO UPDATE "
                            "SET type=EXCLUDED.type, statut=EXCLUDED.statut, justification=EXCLUDED.justification",
                            (a["source"], a["cible"], a["type"], a["statut"], a["justification"]))
            # VAR-1 : les variantes aussi (une soumission sur une variante référence la table exercice).
            for e in banque + list(charger_variantes_demonstrateur({e["id"]: e for e in banque}).values()):
                cur.execute("INSERT INTO exercice VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (exercice_id) DO NOTHING",
                            (e["id"], e["competence"], e["difficulte"], e["type"], e["enonce"], e["tests"], e["statut"], e[CLE_VERSION]))

    # ---------- interaction
    def _existant(self, cur, requete_id) -> Enregistrement | None:
        cur.execute("""SELECT i.interaction_id, i.correct, i.statut_execution, e.competence_id, e.p_predite,
                              e.l_posterior, e.l_prior_suivant, e.modele,
                              e.requete_id, e.config_bkt, e.verdict, e.version_correcteur
                       FROM interaction i JOIN etat_maitrise e USING (interaction_id) WHERE i.requete_id = %s""",
                    (requete_id,))
        r = cur.fetchone()
        if r is None:
            return None
        version = VersionEtat(r[8], r[9], r[10], r[11]) if r[9] is not None else None    # état d'avant B3 : None
        return Enregistrement(r[0], r[1], r[2], r[3], MiseAJour(r[4], r[5], r[6]), r[7], rejoue=True, version=version)

    def traiter(self, apprenant: str, exercice_id: str, competence: str, requete_id: uuid.UUID, reponse: str,
                correct: bool, statut: str, l0: float, calcul: Callable[[float], MiseAJour], modele: str,
                version: VersionEtat) -> Enregistrement:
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
                # Même transaction que l'interaction : les deux lignes sont écrites ensemble ou pas du tout.
                cur.execute("""INSERT INTO etat_maitrise (apprenant_id, competence_id, interaction_id, p_predite, l_posterior,
                                   l_prior_suivant, modele, requete_id, config_bkt, verdict, version_correcteur)
                               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (aid, competence, iid, maj.p_predite, maj.l_posterior, maj.l_prior_suivant, modele,
                             version.requete_id, version.config_bkt, version.verdict, version.version_correcteur))
                return Enregistrement(iid, correct, statut, competence, maj, modele, version=version)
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

    def reponses_passees(self, apprenant: str, limite: int) -> list[ReponsePassee]:
        """HISTO-1 (23/12/2026) : lecture seule de la table interaction, la plus récente d'abord."""
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute("""SELECT exercice_id, horodatage, correct, statut_execution, reponse FROM interaction
                           WHERE apprenant_id=%s ORDER BY interaction_id DESC LIMIT %s""", (uuid_apprenant(apprenant), limite))
            return [ReponsePassee(e, h, bool(c), s, r) for e, h, c, s, r in cur.fetchall()]

    def incidents_passes(self, apprenant: str, limite: int) -> list[ReponsePassee]:
        """HISTO-2 (23/12/2026) : lecture seule de incident_correction (verdict et code, jamais le détail)."""
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute("""SELECT exercice_id, horodatage, verdict, reponse FROM incident_correction
                           WHERE apprenant_id=%s ORDER BY incident_id DESC LIMIT %s""", (uuid_apprenant(apprenant), limite))
            return [ReponsePassee(e, h, False, v, r, comptee=False) for e, h, v, r in cur.fetchall()]

    def enregistrer_recommandation(self, apprenant: str, exercice_id: str, politique: str, score: float, justification: dict):
        aid = uuid_apprenant(apprenant)
        with self._cx() as cx, cx.cursor() as cur:
            cur.execute("INSERT INTO apprenant (apprenant_id, pseudonyme) VALUES (%s,%s) ON CONFLICT DO NOTHING", (aid, apprenant))
            cur.execute("INSERT INTO recommandation (apprenant_id, exercice_id, politique, score, justification) "
                        "VALUES (%s,%s,%s,%s,%s)", (aid, exercice_id, politique, score, json.dumps(justification)))

    # ---------- émission idempotente d'une recommandation (B3)
    def emettre(self, emission_id: uuid.UUID, apprenant: str, demande: dict[str, Any],
                calcul: Callable[[], tuple[dict[str, Any], LigneRecommandation | None]]) -> tuple[dict[str, Any], bool]:
        aid = uuid_apprenant(apprenant)
        with self._cx() as cx, cx.cursor() as cur:
            # Verrou par identifiant : deux émissions identiques simultanées ne calculent et n'écrivent qu'une fois.
            cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (f"emission:{emission_id}",))
            cur.execute("SELECT demande, reponse FROM emission_recommandation WHERE emission_id=%s", (emission_id,))
            r = cur.fetchone()
            if r is not None:
                controler_emission(emission_id, r[0], demande)
                return r[1], True
            reponse, ligne = calcul()          # lit l'état par d'autres connexions ; une exception annule tout
            cur.execute("INSERT INTO apprenant (apprenant_id, pseudonyme) VALUES (%s,%s) ON CONFLICT DO NOTHING",
                        (aid, apprenant))
            rid = None
            if ligne is not None:
                cur.execute("INSERT INTO recommandation (apprenant_id, exercice_id, politique, score, justification) "
                            "VALUES (%s,%s,%s,%s,%s) RETURNING recommandation_id",
                            (aid, ligne.exercice_id, ligne.politique, ligne.score, json.dumps(ligne.justification)))
                rid = cur.fetchone()[0]
            cur.execute("INSERT INTO emission_recommandation (emission_id, apprenant_id, recommandation_id, demande, reponse) "
                        "VALUES (%s,%s,%s,%s,%s)", (emission_id, aid, rid, json.dumps(demande), json.dumps(reponse)))
            return reponse, False
