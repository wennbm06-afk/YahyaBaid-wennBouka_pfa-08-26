"""Tests de l'intégrité de l'état et de l'API, sans base (S8, étape B3, 17/12/2026).

  * version de chaque état : soumission, empreinte de la configuration BKT, verdict, version du correcteur ;
  * atomicité en mémoire : un calcul qui échoue n'écrit rien, et la même requête reste utilisable ;
  * l'aperçu de recommandation ne modifie rien : état complet du stockage comparé avant et après, appels
    répétés, toutes politiques, avec et sans objectif, appels simultanés ;
  * POST /recommandations : même émission = même réponse et une seule ligne d'historique (y compris en
    simultané) ; identifiant réutilisé pour une autre demande = 409 ; erreur = rien d'écrit ; GET déprécié.
Les mêmes propriétés sur PostgreSQL sont dans test_persistance_b3.py.
"""
import copy
import threading
import uuid

import pytest

from pfa08.api.stockage import StockageMemoire
from pfa08.domain_model.sandbox import VERSION_CORRECTEUR
from pfa08.tuteur.service import MODELE, charger_tuteur
from pfa08.tuteur.version_etat import empreinte_bkt
from rejeu_incident import poster_stable, soumettre_stable   # relance après un incident technique du poste

pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from pfa08.api.app import creer_app  # noqa: E402

EXERCICE = "EX-C05-01"
POLITIQUES = ("P0", "P1", "P2")
OBJECTIFS = (None, "C07")


def _solution(tuteur, exercice_id: str = EXERCICE) -> str:
    return tuteur.exercices[exercice_id]["solution"]


def _etat_complet(stockage: StockageMemoire) -> dict:
    """Copie profonde de tout l'état du stockage (verrous exclus), pour comparer avant / après."""
    return copy.deepcopy({k: v for k, v in vars(stockage).items() if not k.startswith("_verrou")})


def _client():
    stockage = StockageMemoire()
    app = creer_app(stockage)
    return TestClient(app), stockage, app.state.tuteur


# ---------------------------------------------------------------- version de l'état

def test_empreinte_stable_et_sensible():
    p = {"L0": 0.2, "T": 0.1, "G": 0.2, "S": 0.1}
    assert empreinte_bkt(MODELE, p) == empreinte_bkt(MODELE, dict(reversed(list(p.items()))))
    assert empreinte_bkt(MODELE, p) != empreinte_bkt(MODELE, {**p, "T": 0.11})
    assert empreinte_bkt(MODELE, p).startswith(MODELE + ":")


def test_chaque_etat_porte_sa_version():
    client, stockage, tuteur = _client()
    rid = uuid.uuid4()
    e = soumettre_stable(tuteur, "ana", EXERCICE, _solution(tuteur), rid)
    assert (e.version.requete_id, e.version.config_bkt, e.version.verdict, e.version.version_correcteur) == \
        (rid, tuteur.config_bkt, "correct", VERSION_CORRECTEUR)
    f = soumettre_stable(tuteur, "ana", EXERCICE, "def x(): pass")
    assert f.version.verdict == "incorrect" and f.version.requete_id != rid
    assert tuteur.config_bkt == empreinte_bkt(MODELE, tuteur.configuration["bkt_apriori"])
    d = poster_stable(client, {"apprenant_id": "bob", "exercice_id": EXERCICE, "code": _solution(tuteur)}).json()
    assert d["maitrise"]["config_bkt"] == tuteur.config_bkt and d["maitrise"]["version_correcteur"] == VERSION_CORRECTEUR


def test_calcul_en_echec_n_ecrit_rien():
    _, stockage, tuteur = _client()
    avant = _etat_complet(stockage)
    rid = uuid.uuid4()

    def en_panne(prior):
        raise RuntimeError("panne pendant la mise à jour")
    with pytest.raises(RuntimeError):
        stockage.traiter("cyr", EXERCICE, "C05", rid, "x", True, "ok", 0.2, en_panne, MODELE, None)
    assert _etat_complet(stockage) == avant
    assert soumettre_stable(tuteur, "cyr", EXERCICE, _solution(tuteur), rid).rejoue is False   # la requête reste libre


# ---------------------------------------------------------------- aperçu sans effet

def _historique_rempli(client, tuteur, apprenant: str) -> None:
    for code in (_solution(tuteur), "def x(): pass", _solution(tuteur)):
        client.post("/interactions", json={"apprenant_id": apprenant, "exercice_id": EXERCICE, "code": code})
    client.post("/recommandations", json={"apprenant_id": apprenant, "emission_id": str(uuid.uuid4())})


def test_apercu_ne_modifie_rien_repete_et_simultane():
    client, stockage, tuteur = _client()
    _historique_rempli(client, tuteur, "dan")
    avant = _etat_complet(stockage)
    reponses = set()
    for _ in range(5):
        for politique in POLITIQUES:
            for objectif in OBJECTIFS:
                params = {"politique": politique} | ({"objectif": objectif} if objectif else {})
                r = client.get("/recommandations/dan/apercu", params=params)
                assert r.status_code == 200
                reponses.add((politique, objectif, r.text))
    # Répété : même réponse à chaque fois pour une même demande (P0 recrée son générateur, même graine).
    assert len(reponses) == len(POLITIQUES) * len(OBJECTIFS)
    erreurs = []

    def lire():
        try:
            for politique in POLITIQUES:
                tuteur.recommander("dan", politique, enregistrer=False)
                tuteur.recommander_objectif("dan", "C07", politique, enregistrer=False)
        except Exception as e:      # remonté au fil principal
            erreurs.append(e)
    fils = [threading.Thread(target=lire) for _ in range(8)]
    for f in fils:
        f.start()
    for f in fils:
        f.join()
    assert erreurs == [] and _etat_complet(stockage) == avant


# ---------------------------------------------------------------- POST /recommandations

def test_emission_idempotente():
    client, stockage, tuteur = _client()
    corps = {"apprenant_id": "eve", "politique": "P2", "emission_id": str(uuid.uuid4())}
    r1 = client.post("/recommandations", json=corps)
    assert r1.status_code == 200 and r1.json()["exercice_id"]
    # L'état change entre-temps : la même émission rend malgré tout la réponse gardée, sans nouvelle ligne.
    client.post("/interactions", json={"apprenant_id": "eve", "exercice_id": r1.json()["exercice_id"],
                                       "code": "def x(): pass"})
    r2 = client.post("/recommandations", json=corps)
    assert r2.status_code == 200 and r2.json() == r1.json()
    assert len(stockage.recommandations) == 1
    autre = client.post("/recommandations", json={**corps, "politique": "P1"})
    assert autre.status_code == 409 and len(stockage.recommandations) == 1


def test_emission_avec_objectif_et_erreurs():
    client, stockage, _ = _client()
    eid = str(uuid.uuid4())
    d = client.post("/recommandations", json={"apprenant_id": "fay", "objectif": "C07", "emission_id": eid}).json()
    assert d["objectif"] == "C07" and stockage.recommandations[-1].justification["objectif"] == "C07"
    n = len(stockage.recommandations)
    assert client.post("/recommandations", json={"apprenant_id": "fay", "objectif": "C99",
                                                 "emission_id": str(uuid.uuid4())}).status_code == 404
    assert client.post("/recommandations", json={"apprenant_id": "fay", "politique": "R2",
                                                 "emission_id": str(uuid.uuid4())}).status_code == 422
    assert client.post("/recommandations", json={"apprenant_id": "fay"}).status_code == 422     # emission_id absent
    assert len(stockage.recommandations) == n


def test_emissions_identiques_simultanees():
    client, stockage, _ = _client()
    corps = {"apprenant_id": "gus", "emission_id": str(uuid.uuid4())}
    reponses = []

    def emettre():
        reponses.append(client.post("/recommandations", json=corps).json())
    fils = [threading.Thread(target=emettre) for _ in range(8)]
    for f in fils:
        f.start()
    for f in fils:
        f.join()
    assert len(reponses) == 8 and all(r == reponses[0] for r in reponses)
    assert len(stockage.recommandations) == 1


def test_get_deprecie_dans_openapi():
    client, _, _ = _client()
    chemins = client.get("/openapi.json").json()["paths"]
    assert chemins["/recommandations/{apprenant_id}"]["get"].get("deprecated") is True
    assert "deprecated" not in chemins["/recommandations"]["post"]
    assert "deprecated" not in chemins["/recommandations/{apprenant_id}/apercu"]["get"]
