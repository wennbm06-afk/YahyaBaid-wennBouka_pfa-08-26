"""Tests des incidents de correction (S8, étape B2, 16/12/2026).

Trois niveaux :
  * bac à sable (domain_model/sandbox.py) : chacun des cinq verdicts est attribué au bon cas, y compris une
    réponse qui imprime l'ancien marqueur de réussite, et les incidents provoqués (lancement impossible, marge
    technique dépassée, exception du bac à sable) ;
  * tuteur (tuteur/service.py) : un incident n'écrit ni estimation BKT ni historique, il est horodaté ; un
    dépassement de temps pédagogique compte comme une réponse fausse ; rejeu contrôlé ;
  * API : forme de la réponse pour un incident (sans cause détaillée), 409 pour un rejeu non conforme.
Les incidents techniques sont provoqués en remplaçant l'exécution (monkeypatch) : on ne peut pas faire tomber
une vraie machine à la demande. Les tests PostgreSQL correspondants sont dans test_persistance_b2.py.
18/12/2026 : les appels au vrai bac à sable qui attendent un verdict pédagogique passent par rejeu_incident.py
(relance après un incident technique du poste) ; les incidents provoqués restent testés sans relance.
"""
import subprocess
import uuid
from datetime import datetime

import pytest

from pfa08.api.stockage import StockageMemoire
from pfa08.domain_model import sandbox
from pfa08.domain_model.sandbox import VERDICTS, VERDICTS_PEDAGOGIQUES, ResultatExecution, executer
from pfa08.tuteur.incidents import IncidentCorrection, RejeuNonConforme
from pfa08.tuteur.service import charger_tuteur
from rejeu_incident import executer_stable as _executer, soumettre_stable

TESTS = "assert double(2) == 4\nassert double(-1) == -2\n"
JUSTE = "def double(x):\n    return 2 * x\n"
EXERCICE = "EX-C05-01"
COMPETENCE = "C05"


def _solution(exercice_id: str) -> str:
    return next(e["solution"] for e in charger_tuteur(StockageMemoire()).exercices.values() if e["id"] == exercice_id)


def _soumettre(tuteur, apprenant: str, code: str, requete_id: uuid.UUID | None = None):
    return soumettre_stable(tuteur, apprenant, EXERCICE, code, requete_id)


# ---------------------------------------------------------------- bac à sable : cinq verdicts

@pytest.mark.parametrize("code, statut, verdict", [
    (JUSTE, "ok", "correct"),
    ("def double(x):\n    return x\n", "echec_test", "incorrect"),
    ("def double(x:\n    return x\n", "erreur", "incorrect"),                 # erreur de syntaxe de l'apprenant
    ("def double(x):\n    return x.inexistant\n", "erreur", "incorrect"),
    ("import sys\nsys.exit(0)\n", "erreur", "incorrect"),                      # sortie volontaire : pas une réussite
])
def test_verdicts_pedagogiques(code, statut, verdict):
    r = _executer(code, TESTS)
    assert (r.statut, r.verdict, r.reussi) == (statut, verdict, statut == "ok")
    assert r.pedagogique


def test_ancien_marqueur_imprime_par_l_apprenant_ne_vaut_pas_reussite():
    # De S2 au 15/12/2026, imprimer ce marqueur puis quitter faisait passer une réponse fausse pour juste.
    code = "def double(x):\n    return 0\nprint('__TOUS_LES_TESTS_PASSENT__')\nimport os\nos._exit(0)\n"
    r = _executer(code, TESTS)
    assert not r.reussi and r.verdict == "incorrect"


def test_boucle_sans_fin_depasse_la_limite_pedagogique():
    r = _executer("while True:\n    pass\n", TESTS, timeout_s=0.5)
    assert (r.statut, r.verdict) == ("timeout", "temps_depasse") and "limite pédagogique" in r.detail


def test_code_termine_mais_trop_lent_depasse_la_limite():
    r = _executer("import time\ntime.sleep(0.6)\n" + JUSTE, TESTS, timeout_s=0.2)
    assert r.verdict == "temps_depasse"
    assert _executer("import time\ntime.sleep(0.6)\n" + JUSTE, TESTS, timeout_s=3).verdict == "correct"


def test_tests_non_compilables_erreur_du_correcteur():
    r = executer(JUSTE, "assert double(2) == (\n")
    assert (r.statut, r.verdict) == ("erreur_correcteur", "erreur_correcteur") and not r.pedagogique
    assert "non compilables" in r.detail


def test_marge_technique_depassee_incident(monkeypatch):
    # Marge nulle : l'interpréteur ne peut pas atteindre le code de l'apprenant à temps (démarrage trop lent).
    r = executer(JUSTE, TESTS, marge_s=0.0)
    assert (r.statut, r.verdict) == ("incident_technique", "incident_technique") and not r.pedagogique
    assert "marge technique" in r.detail


def test_lancement_impossible_incident(monkeypatch):
    def refuser(*a, **k):
        raise OSError("interpréteur introuvable")
    monkeypatch.setattr(sandbox.subprocess, "Popen", refuser)
    r = executer(JUSTE, TESTS)
    assert r.verdict == "incident_technique" and "OSError" in r.detail


def test_harnais_arrete_avant_le_code_incident():
    # Processus terminé sans ligne de statut et sans fichier « debut » : la faute n'est pas imputable au code.
    statut, detail = sandbox._classer("jeton", 1, "", None)
    assert statut == "incident_technique" and "avant le code" in detail
    assert sandbox._classer("jeton", 3, "", 1.0)[0] == "erreur"              # sortie brutale pendant le code
    assert sandbox._classer("jeton", 0, "x\njeton ok\n", 1.0) == ("ok", "")


def test_signal_exterieur_incident():
    assert sandbox._classer("jeton", -9, "", 1.0)[0] == "incident_technique"


def test_table_des_verdicts():
    assert set(VERDICTS.values()) == {"correct", "incorrect", "temps_depasse", "erreur_correcteur",
                                      "incident_technique"}
    assert VERDICTS_PEDAGOGIQUES == {"correct", "incorrect", "temps_depasse"}


# ---------------------------------------------------------------- tuteur : incident sans mise à jour BKT

def _incident(*a, **k):
    return ResultatExecution(False, "incident_technique", "", "provoqué par le test")


def test_incident_sans_mise_a_jour_bkt_ni_historique(monkeypatch):
    stockage = StockageMemoire()
    tuteur = charger_tuteur(stockage)
    avant = tuteur.etat("ana")
    monkeypatch.setattr("pfa08.tuteur.service.executer", _incident)
    i = tuteur.soumettre("ana", EXERCICE, "x = 1")
    assert isinstance(i, IncidentCorrection) and i.verdict == "incident_technique"
    assert isinstance(i.horodatage, datetime) and i.horodatage.tzinfo is not None
    assert i.version_correcteur == sandbox.VERSION_CORRECTEUR and i.competence_id == COMPETENCE
    assert tuteur.etat("ana") == avant                            # aucune estimation, aucun historique
    assert stockage.incidents() == [i]


def test_erreur_du_correcteur_sans_mise_a_jour(monkeypatch):
    stockage = StockageMemoire()
    tuteur = charger_tuteur(stockage)
    tuteur.exercices[EXERCICE] = {**tuteur.exercices[EXERCICE], "tests": "assert (\n"}
    i = tuteur.soumettre("bea", EXERCICE, _solution(EXERCICE))
    assert isinstance(i, IncidentCorrection) and i.verdict == "erreur_correcteur"
    assert stockage.maitrises("bea") == {} and stockage.historique("bea") == []


def test_temps_depasse_compte_comme_reponse_fausse():
    stockage = StockageMemoire()
    tuteur = charger_tuteur(stockage)
    tuteur.exercices[EXERCICE] = {**tuteur.exercices[EXERCICE], "limite_temps_s": 0.3}   # limite de l'exercice
    e = _soumettre(tuteur, "cyr", "while True:\n    pass\n")
    assert e.statut_execution == "timeout" and e.correct is False
    assert stockage.historique("cyr") == [(EXERCICE, False)]
    assert stockage.maitrises("cyr")[COMPETENCE] == e.maj.l_prior_suivant


def test_rejeu_controle_apres_incident(monkeypatch):
    stockage = StockageMemoire()
    tuteur = charger_tuteur(stockage)
    rid, code = uuid.uuid4(), _solution(EXERCICE)
    monkeypatch.setattr("pfa08.tuteur.service.executer", _incident)
    tuteur.soumettre("dan", EXERCICE, code, rid)
    tuteur.soumettre("dan", EXERCICE, code, rid)                   # deuxième incident : gardé aussi
    with pytest.raises(RejeuNonConforme):
        tuteur.soumettre("dan", EXERCICE, "def autre(): pass", rid)
    monkeypatch.undo()                                             # la machine est réparée : rejeu
    e = _soumettre(tuteur, "dan", code, rid)
    assert e.correct and not getattr(e, "rejoue", False)
    provoques = [i for i in stockage.incidents() if i.detail == "provoqué par le test"]
    assert len(provoques) == 2 and stockage.historique("dan") == [(EXERCICE, True)]


def test_requete_deja_comptee_n_est_pas_corrigee_a_nouveau(monkeypatch):
    tuteur = charger_tuteur(StockageMemoire())
    rid = uuid.uuid4()
    premiere = _soumettre(tuteur, "eve", _solution(EXERCICE), rid)
    appels = []
    monkeypatch.setattr("pfa08.tuteur.service.executer", lambda *a, **k: appels.append(a) or _incident())
    rejouee = tuteur.soumettre("eve", EXERCICE, _solution(EXERCICE), rid)
    assert appels == [] and rejouee.rejoue and rejouee.interaction_id == premiere.interaction_id


# ---------------------------------------------------------------- API

def test_api_incident_et_rejeu_non_conforme(monkeypatch):
    pytest.importorskip("httpx")
    from fastapi.testclient import TestClient
    from pfa08.api.app import creer_app
    client = TestClient(creer_app(StockageMemoire()))
    rid = str(uuid.uuid4())
    monkeypatch.setattr("pfa08.tuteur.service.executer",
                        lambda *a, **k: ResultatExecution(False, "erreur_correcteur", "", "assert double(2) == ("))
    r = client.post("/interactions", json={"apprenant_id": "fay", "exercice_id": EXERCICE, "code": "x = 1",
                                           "requete_id": rid})
    assert r.status_code == 200
    d = r.json()
    assert (d["verdict"], d["statut_execution"], d["correct"], d["maitrise"], d["interaction_id"]) == \
        ("erreur_correcteur", "erreur_correcteur", None, None, None)
    assert d["incident"]["rejouable"] and d["incident"]["incident_id"] == 1 and d["incident"]["horodatage"]
    assert "double" not in r.text                                  # la cause (qui peut citer les tests) reste côté serveur
    assert client.get("/etat/fay").json()["maitrise"] == {}
    r2 = client.post("/interactions", json={"apprenant_id": "fay", "exercice_id": EXERCICE, "code": "x = 2",
                                            "requete_id": rid})
    assert r2.status_code == 409


def test_api_verdict_pedagogique():
    pytest.importorskip("httpx")
    from fastapi.testclient import TestClient
    from pfa08.api.app import creer_app
    client = TestClient(creer_app(StockageMemoire()))
    d = client.post("/interactions", json={"apprenant_id": "gus", "exercice_id": EXERCICE,
                                           "code": _solution(EXERCICE)}).json()
    assert d["verdict"] == "correct" and d["incident"] is None and d["maitrise"]["competence_id"] == COMPETENCE


def test_timeout_du_processus_parent_sans_debut_incident(monkeypatch):
    # Délai dépassé alors que le harnais n'a jamais écrit « debut » : classé incident, pas temps dépassé.
    class Bloque:
        returncode = None
        stdin = type("E", (), {"write": lambda s, x: None, "close": lambda s: None})()

        def __init__(self, *a, **k):
            pass

        def poll(self):
            return None

        def kill(self):
            pass

        def communicate(self, timeout=None):
            if timeout is not None:
                raise subprocess.TimeoutExpired("python", timeout)
            return "", ""
    monkeypatch.setattr(sandbox.subprocess, "Popen", Bloque)
    r = executer(JUSTE, TESTS, marge_s=0.1)
    assert r.verdict == "incident_technique"
