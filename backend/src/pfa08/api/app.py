"""API du démonstrateur : réponse -> correction isolée -> mise à jour BKT persistée -> recommandation.

Persistance : PostgreSQL si la variable d'environnement PFA08_DSN est définie, mémoire sinon.
Lancer : PFA08_DSN=postgresql://... uvicorn pfa08.api.app:app   (depuis backend/src/)
"""
from __future__ import annotations

import os
import uuid

import yaml
from fastapi import FastAPI, HTTPException

from pfa08.chemins import RACINE_BACKEND
from pfa08.api.contrats import EtatMaitrise, NomPolitique, Recommandation, ResultatInteraction, SoumissionReponse
from pfa08.api.stockage import StockageMemoire, StockagePostgres
from pfa08.domain_model.graph import charger_referentiel
from pfa08.domain_model.sandbox import executer
from pfa08.knowledge_tracing.bkt import ParametresBKT
from pfa08.knowledge_tracing.etat import mettre_a_jour
from pfa08.recommendation.politiques import Contexte, Exercice, Recommandeur

CFG = yaml.safe_load((RACINE_BACKEND / "configs/recommandation.yaml").read_text(encoding="utf-8"))
BANQUE = {e["id"]: e for e in yaml.safe_load(
    (RACINE_BACKEND / "domain_model/exercises/echantillon_v0.yaml").read_text(encoding="utf-8"))["exercices"]}
# A priori Python : aucun paramètre ASSISTments transféré (expertise S1 §2.2)
PARAMS_PYTHON = ParametresBKT(**CFG["bkt_apriori"])
MODELE = "bkt-v1-apriori"


def creer_app(stockage=None) -> FastAPI:
    if stockage is None:
        dsn = os.environ.get("PFA08_DSN")
        stockage = StockagePostgres(dsn) if dsn else StockageMemoire()
        if dsn:
            stockage.initialiser()
    ref = charger_referentiel(RACINE_BACKEND / "domain_model")
    recommandeur = Recommandeur(ref, [Exercice(e["id"], e["competence"], e["difficulte"]) for e in BANQUE.values()], CFG)
    app = FastAPI(title="PFA 08 — Tuteur pédagogique intelligent", version="0.5.0")
    app.state.stockage = stockage

    @app.get("/sante")
    def sante():
        return {"statut": "ok", "exercices_charges": len(BANQUE), "stockage": type(stockage).__name__}

    @app.post("/interactions", response_model=ResultatInteraction)
    def soumettre(s: SoumissionReponse):
        ex = BANQUE.get(s.exercice_id)
        if ex is None:
            raise HTTPException(404, "exercice inconnu")
        r = executer(s.code, ex["tests"])                 # correction isolée (aucun état lu ni écrit)
        ok = r.reussi
        # p_t est calculée à partir du prior seul ; la réponse n'intervient que dans le posterior (bkt.py)
        e = stockage.traiter(s.apprenant_id, ex["id"], ex["competence"], s.requete_id or uuid.uuid4(), s.code, ok,
                             r.statut, PARAMS_PYTHON.L0, lambda prior: mettre_a_jour(prior, ok, PARAMS_PYTHON), MODELE)
        return ResultatInteraction(
            interaction_id=e.interaction_id, correct=e.correct, statut_execution=e.statut_execution,
            maitrise=EtatMaitrise(competence_id=e.competence_id, p_predite=e.maj.p_predite, l_posterior=e.maj.l_posterior,
                                  l_prior_suivant=e.maj.l_prior_suivant, modele=e.modele))

    @app.get("/etat/{apprenant_id}")
    def etat(apprenant_id: str):
        return {"apprenant_id": apprenant_id, "maitrise": stockage.maitrises(apprenant_id),
                "historique": stockage.historique(apprenant_id)}

    @app.get("/recommandations/{apprenant_id}", response_model=Recommandation)
    def recommander(apprenant_id: str, politique: NomPolitique = "P2"):
        # La validation du nom (P0, P1, P2 ; anciens noms R0-R2 refusés) est faite par FastAPI via NomPolitique : 422.
        m = {c: PARAMS_PYTHON.L0 for c in ref.competences} | stockage.maitrises(apprenant_id)
        rec = recommandeur.recommander(Contexte(m, stockage.historique(apprenant_id), CFG["mode_graphe_demonstrateur"]), politique)
        if rec.exercice:
            stockage.enregistrer_recommandation(apprenant_id, rec.exercice.id, politique, rec.score or 0.0, rec.justification)
        return Recommandation(statut=rec.statut, politique=politique, exercice_id=rec.exercice.id if rec.exercice else None,
                              score=rec.score, justification=rec.justification)

    return app


app = creer_app()
