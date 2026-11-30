"""Squelette FastAPI du démonstrateur (S2) : boucle réponse -> correction isolée -> mise à jour BKT.

Stockage en mémoire pour le prototype ; la persistance PostgreSQL (sql/schema.sql) est branchée en S5.
Lancer : uvicorn pfa08.api.app:app --reload   (depuis src/)
"""
from __future__ import annotations

from pathlib import Path

import yaml
from fastapi import FastAPI, HTTPException

from pfa08.api.contrats import EtatMaitrise, ResultatInteraction, SoumissionReponse
from pfa08.domain_model.sandbox import executer
from pfa08.knowledge_tracing.bkt import ParametresBKT

RACINE = Path(__file__).resolve().parents[3]
BANQUE = {e["id"]: e for e in yaml.safe_load(
    (RACINE / "domain_model/exercises/echantillon_v0.yaml").read_text(encoding="utf-8"))["exercices"]}
# A priori raisonnables pour Python (pas de transfert des paramètres ASSISTments, cf. expertise 2.2)
PARAMS_PYTHON = ParametresBKT(L0=0.2, T=0.15, G=0.15, S=0.1)

app = FastAPI(title="PFA 08 — Tuteur pédagogique intelligent", version="0.2.0")
_prior: dict[tuple[str, str], float] = {}
_compteur = {"interaction": 0}


@app.get("/sante")
def sante():
    return {"statut": "ok", "exercices_charges": len(BANQUE)}


@app.post("/interactions", response_model=ResultatInteraction)
def soumettre(s: SoumissionReponse):
    ex = BANQUE.get(s.exercice_id)
    if ex is None:
        raise HTTPException(404, "exercice inconnu")
    p = PARAMS_PYTHON
    cle = (s.apprenant_id, ex["competence"])
    L = _prior.get(cle, p.L0)
    p_t = L * (1 - p.S) + (1 - L) * p.G                    # 1) prédiction AVANT correction
    r = executer(s.code, ex["tests"])                      # 2) correction isolée
    c = 1 if r.reussi else 0
    post = L * (1 - p.S) / p_t if c else L * p.S / (L * p.S + (1 - L) * (1 - p.G))   # 3) posterior
    suivant = post + (1 - post) * p.T                      # 4) transition
    _prior[cle] = suivant
    _compteur["interaction"] += 1
    return ResultatInteraction(
        interaction_id=_compteur["interaction"], correct=bool(c), statut_execution=r.statut,
        maitrise=EtatMaitrise(competence_id=ex["competence"], p_predite=p_t, l_posterior=post,
                              l_prior_suivant=suivant, modele="bkt-v1-apriori"))
