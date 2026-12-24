"""Sessions visibles par leur titulaire (SESSIONS-1, 23/12/2026) : GET /moi/sessions, fermeture d'une session,
déconnexion des autres appareils.

Vérifie : libellé d'appareil tiré du User-Agent (Edge et Opera avant Chrome, Android avant Linux, inconnu -> None) ;
la session de la requête est marquée et vient en premier ; aucune sortie ne contient le jeton ni l'empreinte ;
fermer une session d'un autre appareil la rend inutilisable (401) sans toucher à celle-ci ; un identifiant inconnu
ou celui d'une session d'un autre compte donne 404 ; « déconnexion des autres » garde la session de la requête ;
la dernière activité n'est réécrite qu'après `activite_pas_s` secondes.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from pfa08.comptes import mots_de_passe
from pfa08.comptes.depot import DepotComptesMemoire
from pfa08.comptes.service import ServiceComptes
from pfa08.comptes.sessions import identifiant_public, libelle_appareil

pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from pfa08.api.app import creer_app, lire_configuration  # noqa: E402
from pfa08.api.stockage import StockageMemoire  # noqa: E402

MDP = "un-mot-de-passe-solide"
UA_CHROME_WINDOWS = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                     "Chrome/131.0.0.0 Safari/537.36")
UA_FIREFOX_ANDROID = "Mozilla/5.0 (Android 14; Mobile; rv:133.0) Gecko/133.0 Firefox/133.0"
UA_EDGE = UA_CHROME_WINDOWS + " Edg/131.0.0.0"
UA_SAFARI_IPHONE = ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) "
                    "Version/18.1 Mobile/15E148 Safari/604.1")


def test_libelle_appareil():
    assert libelle_appareil(UA_CHROME_WINDOWS) == "Chrome · Windows"
    assert libelle_appareil(UA_EDGE) == "Edge · Windows"
    assert libelle_appareil(UA_FIREFOX_ANDROID) == "Firefox · Android"
    assert libelle_appareil(UA_SAFARI_IPHONE) == "Safari · iPhone"
    # MOBILE-1 : en-tête de l'application mobile (mobile/src/api/client.ts)
    assert libelle_appareil("PFA08Mobile/1.0 (Android)") == "Application mobile · Android"
    assert libelle_appareil("PFA08Mobile/1.0 (iPhone)") == "Application mobile · iPhone"
    assert libelle_appareil("testclient") is None and libelle_appareil(None) is None and libelle_appareil("") is None


@pytest.fixture()
def client():
    return TestClient(creer_app(StockageMemoire()))


def ouvrir(client, pseudonyme, ua, inscription=False):
    route = "/comptes" if inscription else "/sessions"
    r = client.post(route, json={"pseudonyme": pseudonyme, "mot_de_passe": MDP}, headers={"User-Agent": ua})
    assert r.status_code in (200, 201), r.text
    return {"Authorization": f"Bearer {r.json()['jeton']}"}, r.json()["jeton"]


def test_liste_marque_la_session_actuelle_sans_secret(client):
    pc, jeton_pc = ouvrir(client, "lea", UA_CHROME_WINDOWS, inscription=True)
    tel, jeton_tel = ouvrir(client, "lea", UA_FIREFOX_ANDROID)
    r = client.get("/moi/sessions", headers=tel)
    assert r.status_code == 200
    liste = r.json()
    assert [s["appareil"] for s in liste] == ["Firefox · Android", "Chrome · Windows"]
    assert [s["actuelle"] for s in liste] == [True, False]
    texte = r.text
    for secret in (jeton_pc, jeton_tel, mots_de_passe.empreinte_jeton(jeton_pc), mots_de_passe.empreinte_jeton(jeton_tel)):
        assert secret not in texte
    assert client.get("/moi/sessions").status_code == 401


def test_fermer_une_session_d_un_autre_appareil(client):
    pc, _ = ouvrir(client, "noe", UA_CHROME_WINDOWS, inscription=True)
    tel, _ = ouvrir(client, "noe", UA_FIREFOX_ANDROID)
    autre = next(s for s in client.get("/moi/sessions", headers=pc).json() if not s["actuelle"])
    assert client.post(f"/moi/sessions/{autre['identifiant']}/fermer", headers=pc).status_code == 204
    assert client.get("/moi", headers=tel).status_code == 401                 # le téléphone est déconnecté
    assert client.get("/moi", headers=pc).status_code == 200                  # cet appareil reste connecté
    assert client.post(f"/moi/sessions/{autre['identifiant']}/fermer", headers=pc).status_code == 404
    assert client.post("/moi/sessions/0000000000000000/fermer", headers=pc).status_code == 404


def test_impossible_de_fermer_la_session_d_un_autre_compte(client):
    a, _ = ouvrir(client, "ines", UA_CHROME_WINDOWS, inscription=True)
    b, _ = ouvrir(client, "omar", UA_FIREFOX_ANDROID, inscription=True)
    (session_b,) = client.get("/moi/sessions", headers=b).json()
    assert client.post(f"/moi/sessions/{session_b['identifiant']}/fermer", headers=a).status_code == 404
    assert client.get("/moi", headers=b).status_code == 200


def test_deconnexion_des_autres_garde_celle_ci(client):
    pc, _ = ouvrir(client, "sara", UA_CHROME_WINDOWS, inscription=True)
    tel, _ = ouvrir(client, "sara", UA_FIREFOX_ANDROID)
    tablette, _ = ouvrir(client, "sara", UA_SAFARI_IPHONE)
    assert client.post("/moi/deconnexion-autres", headers=pc).status_code == 204
    assert client.get("/moi", headers=tel).status_code == 401 and client.get("/moi", headers=tablette).status_code == 401
    (seule,) = client.get("/moi/sessions", headers=pc).json()
    assert seule["actuelle"] and seule["appareil"] == "Chrome · Windows"
    assert client.get("/moi", headers=pc).json()["sessions_actives"] == 1


def test_derniere_activite_notee_par_pas():
    config = lire_configuration()["comptes"]
    instant = [datetime(2026, 12, 23, 10, 0, tzinfo=timezone.utc)]
    service = ServiceComptes(DepotComptesMemoire(), config, horloge=lambda: instant[0])
    jeton = service.inscrire("vue", MDP, "Chrome · Windows").jeton
    def vue():
        (s,) = service.sessions("vue", jeton)
        return s.vue_le
    assert vue() == instant[0]
    debut = instant[0]
    instant[0] = debut + timedelta(seconds=config["activite_pas_s"] - 1)
    service.pseudonyme_de(jeton)
    assert vue() == debut                                                     # pas encore réécrite
    instant[0] = debut + timedelta(seconds=config["activite_pas_s"])
    service.pseudonyme_de(jeton)
    assert vue() == instant[0]


def test_identifiant_public_stable_et_distinct_de_l_empreinte():
    e = mots_de_passe.empreinte_jeton("jeton-exemple")
    assert identifiant_public(e) == identifiant_public(e) and len(identifiant_public(e)) == 16
    assert identifiant_public(e) not in e
