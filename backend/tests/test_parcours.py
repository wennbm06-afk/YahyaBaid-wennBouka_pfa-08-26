"""Tests du parcours (PARCOURS-1, 22/12/2026) : finir la compétence commencée avant d'en ouvrir une autre.

Vérifie : un exercice est validé par lui-même ou par une variante ; l'avancement compte les exercices validés par
compétence ; un exercice dont la correction et celles de ses variantes ont été vues est épuisé et ne retient pas
l'apprenant ; par l'API, après une réussite le tuteur reste sur la compétence (justification "parcours"), puis la
quitte quand ses trois exercices sont réussis ; un objectif choisi sur la carte en sort, la compétence restant
incomplète ; règle désactivée, la recommandation est celle de la politique seule.
"""
from __future__ import annotations

import pytest

from pfa08.recommendation.politiques import Contexte
from pfa08.tuteur import parcours
from pfa08.tuteur.banque import charger_banque_demonstrateur
from pfa08.tuteur.variantes import charger_variantes_demonstrateur

pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from pfa08.api.app import creer_app  # noqa: E402
from pfa08.api.stockage import StockageMemoire  # noqa: E402

BANQUE = {e["id"]: e for e in charger_banque_demonstrateur()}
VARIANTES = charger_variantes_demonstrateur(BANQUE)
TOUS = BANQUE | VARIANTES


def test_validation_par_variante_et_avancement():
    historique = [("EX-C01-01", False), ("EX-C01-01-V2", True), ("EX-C05-01", True), ("EX-INCONNU", True)]
    valides = parcours.exercices_valides(historique, TOUS.get)
    assert valides == {"EX-C01-01", "EX-C05-01"}
    a = parcours.avancement(BANQUE, valides)
    assert a["C01"] == {"valides": 1, "total": 3} and a["C05"] == {"valides": 1, "total": 3}
    assert sum(x["total"] for x in a.values()) == len(BANQUE)


def test_exercice_epuise_seulement_si_toutes_ses_corrections_sont_vues():
    vues = {"EX-C01-01", "EX-C01-01-V1", "EX-C01-01-V2"}
    assert parcours.exercices_epuises(BANQUE, VARIANTES, vues) == set()
    assert parcours.exercices_epuises(BANQUE, VARIANTES, vues | {"EX-C01-01-V3"}) == {"EX-C01-01"}


def test_competence_epuisee_ne_retient_pas():
    from pfa08.api.stockage import StockageMemoire
    from pfa08.tuteur.service import charger_tuteur
    t = charger_tuteur(StockageMemoire())
    de_c01 = [e for e in BANQUE if BANQUE[e]["competence"] == "C01"]
    historique = [(de_c01[0], True)]
    ctx = Contexte(t._contexte("x").maitrise, historique, "livre")
    rec = parcours.recommander_dans_competence(t.recommandeur, ctx, "P2", historique, t.trouver, set())
    assert rec.exercice.id in de_c01[1:] and rec.justification["parcours"] == {"competence": "C01", "valides": 1, "total": 3}
    assert parcours.recommander_dans_competence(t.recommandeur, ctx, "P2", historique, t.trouver, set(de_c01[1:])) is None


@pytest.fixture()
def client():
    return TestClient(creer_app(StockageMemoire()))


def _reussir(client, apprenant: str, exercice_id: str) -> None:
    r = client.post("/interactions", json={"apprenant_id": apprenant, "exercice_id": exercice_id,
                                           "code": TOUS[exercice_id]["solution"]})
    assert r.status_code == 200 and r.json()["correct"] is True, r.text


def test_reste_sur_la_competence_puis_la_quitte(client):
    a = "parcours-a"
    premier = client.get(f"/recommandations/{a}").json()["exercice_id"]
    competence = BANQUE[premier]["competence"]
    _reussir(client, a, premier)
    faits = [premier]
    for k in (1, 2):
        rec = client.get(f"/recommandations/{a}").json()
        assert BANQUE[rec["exercice_id"]]["competence"] == competence and rec["exercice_id"] not in faits
        assert rec["justification"]["parcours"] == {"competence": competence, "valides": k, "total": 3}
        assert client.get(f"/etat/{a}").json()["avancement"][competence] == {"valides": k, "total": 3}
        _reussir(client, a, rec["exercice_id"])
        faits.append(rec["exercice_id"])
    suivante = client.get(f"/recommandations/{a}").json()
    assert "parcours" not in suivante["justification"]
    assert client.get(f"/etat/{a}").json()["avancement"][competence] == {"valides": 3, "total": 3}


def test_objectif_sur_la_carte_laisse_la_competence_incomplete(client):
    a = "parcours-b"
    premier = client.get(f"/recommandations/{a}").json()["exercice_id"]
    competence = BANQUE[premier]["competence"]
    _reussir(client, a, premier)
    autre = next(e["competence"] for e in BANQUE.values() if e["competence"] != competence)
    rec = client.get(f"/recommandations/{a}", params={"objectif": autre}).json()
    assert BANQUE[rec["exercice_id"]]["competence"] == autre and "parcours" not in rec["justification"]
    assert client.get(f"/etat/{a}").json()["avancement"][competence] == {"valides": 1, "total": 3}


def test_regle_desactivee_politique_seule(client):
    a = "parcours-c"
    premier = client.get(f"/recommandations/{a}").json()["exercice_id"]
    _reussir(client, a, premier)
    tuteur = client.app.state.tuteur
    tuteur.parcours_actif = False
    attendu = tuteur.recommandeur.recommander(tuteur._contexte(a), "P2")
    rec = client.get(f"/recommandations/{a}").json()
    assert rec["exercice_id"] == attendu.exercice.id and "parcours" not in rec["justification"]
