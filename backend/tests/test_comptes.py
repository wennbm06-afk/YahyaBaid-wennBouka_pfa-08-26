"""Tests des comptes et du contrôle d'accès (étape UI-1, 22/12/2026), par l'API, stockage en mémoire.

Vérifié : un pseudonyme est unique (à la casse près, et s'il a déjà un historique sans compte) ; chaque compte a sa
session et ne voit que ses données (401 sans session, 403 avec celle d'un autre) ; déconnexion, déconnexion
partout, changement de mot de passe et expiration ferment bien les sessions ; trop d'échecs bloquent la connexion ;
le mot de passe et le jeton ne sont jamais conservés en clair ; un identifiant sans compte garde le contrat S5.
"""
import uuid
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from pfa08.api.app import creer_app, lire_configuration
from pfa08.api.stockage import StockageMemoire
from pfa08.comptes import mots_de_passe

MDP = "un-mot-de-passe-solide"
CONFIG = lire_configuration()["comptes"]


@pytest.fixture
def client():
    return TestClient(creer_app(StockageMemoire()))


def _inscrire(client, pseudonyme, mdp=MDP):
    return client.post("/comptes", json={"pseudonyme": pseudonyme, "mot_de_passe": mdp})


def _entete(session):
    return {"Authorization": f"Bearer {session['jeton']}"}


def _exercice(client):
    return client.get("/exercices").json()[0]["id"]


# ---------- unicité du pseudonyme
def test_inscription_ouvre_une_session(client):
    r = _inscrire(client, "alice")
    assert r.status_code == 201
    corps = r.json()
    assert corps["pseudonyme"] == "alice" and len(corps["jeton"]) >= 40 and corps["expire_le"]
    assert client.get("/moi", headers=_entete(corps)).json()["pseudonyme"] == "alice"


def test_meme_nom_refuse_une_seconde_fois(client):
    assert _inscrire(client, "alice").status_code == 201
    second = _inscrire(client, "alice", "un-autre-mot-de-passe")
    assert second.status_code == 409 and "déjà utilisé" in second.json()["detail"]


def test_unicite_sans_tenir_compte_de_la_casse(client):
    assert _inscrire(client, "Alice").status_code == 201
    assert _inscrire(client, "ALICE").status_code == 409
    assert _inscrire(client, "alice").status_code == 409


def test_nom_deja_porteur_d_un_historique_refuse(client):
    # Un identifiant anonyme a déjà travaillé : l'inscription sous ce nom lui volerait sa progression.
    client.post("/interactions", json={"apprenant_id": "ancien", "exercice_id": _exercice(client), "code": "x = 1"})
    assert _inscrire(client, "ancien").status_code == 409


@pytest.mark.parametrize("pseudonyme, mdp", [("ab", MDP), ("nom avec espace", MDP), ("élève", MDP), ("bob", "court")])
def test_saisies_invalides_refusees(client, pseudonyme, mdp):
    assert _inscrire(client, pseudonyme, mdp).status_code == 422


# ---------- chacun sa session, chacun ses données
def test_chaque_compte_ne_voit_que_ses_donnees(client):
    alice, bob = _inscrire(client, "alice").json(), _inscrire(client, "bob").json()
    assert client.get("/etat/alice", headers=_entete(alice)).status_code == 200
    assert client.get("/etat/alice").status_code == 401                         # sans session
    assert client.get("/etat/alice", headers=_entete(bob)).status_code == 403    # session d'un autre
    assert client.get("/etat/ALICE", headers=_entete(bob)).status_code == 403    # la casse ne contourne pas
    assert client.get("/etat/alice", headers={"Authorization": "Bearer faux"}).status_code == 401


def test_toutes_les_routes_d_un_apprenant_sont_protegees(client):
    alice, bob = _inscrire(client, "alice").json(), _inscrire(client, "bob").json()
    exercice = _exercice(client)
    appels = [
        ("post", "/interactions", {"apprenant_id": "alice", "exercice_id": exercice, "code": "x = 1"}),
        ("post", "/recommandations", {"apprenant_id": "alice", "politique": "P2", "emission_id": str(uuid.uuid4())}),
        ("get", "/recommandations/alice", None),
        ("get", "/recommandations/alice/apercu", None),
        ("post", "/aide", {"apprenant_id": "alice", "question": "boucle for", "niveau_aide": "rappel"}),
    ]
    for methode, chemin, corps in appels:
        envoyer = getattr(client, methode)
        options = {"json": corps} if corps else {}
        assert envoyer(chemin, **options).status_code == 401, chemin
        assert envoyer(chemin, headers=_entete(bob), **options).status_code == 403, chemin
        if corps and "emission_id" in corps:
            options = {"json": {**corps, "emission_id": str(uuid.uuid4())}}
        assert envoyer(chemin, headers=_entete(alice), **options).status_code == 200, chemin


def test_identifiant_sans_compte_garde_le_contrat_s5(client):
    _inscrire(client, "alice")
    assert client.get("/etat/anonyme").status_code == 200
    assert client.get("/recommandations/anonyme/apercu").status_code == 200


# ---------- connexion, déconnexion
def test_connexion_avec_le_bon_mot_de_passe_seulement(client):
    _inscrire(client, "alice")
    assert client.post("/sessions", json={"pseudonyme": "alice", "mot_de_passe": MDP}).status_code == 200
    faux = client.post("/sessions", json={"pseudonyme": "alice", "mot_de_passe": "mauvais-mot"})
    inconnu = client.post("/sessions", json={"pseudonyme": "personne", "mot_de_passe": MDP})
    assert faux.status_code == inconnu.status_code == 401
    assert faux.json()["detail"] == inconnu.json()["detail"]      # ne dit pas lequel des deux est faux


def test_connexion_insensible_a_la_casse_rend_le_nom_choisi(client):
    _inscrire(client, "Alice")
    session = client.post("/sessions", json={"pseudonyme": "alice", "mot_de_passe": MDP}).json()
    assert session["pseudonyme"] == "Alice"


def test_deux_sessions_independantes_et_deconnexion(client):
    premiere = _inscrire(client, "alice").json()
    seconde = client.post("/sessions", json={"pseudonyme": "alice", "mot_de_passe": MDP}).json()
    assert premiere["jeton"] != seconde["jeton"]
    assert client.get("/moi", headers=_entete(seconde)).json()["sessions_actives"] == 2
    assert client.post("/sessions/deconnexion", headers=_entete(premiere)).status_code == 204
    assert client.get("/moi", headers=_entete(premiere)).status_code == 401
    assert client.get("/moi", headers=_entete(seconde)).status_code == 200      # l'autre session reste ouverte


def test_deconnexion_partout(client):
    premiere = _inscrire(client, "alice").json()
    seconde = client.post("/sessions", json={"pseudonyme": "alice", "mot_de_passe": MDP}).json()
    assert client.post("/moi/deconnexion-partout", headers=_entete(premiere)).status_code == 204
    assert client.get("/moi", headers=_entete(premiere)).status_code == 401
    assert client.get("/moi", headers=_entete(seconde)).status_code == 401


def test_changement_de_mot_de_passe(client):
    courante = _inscrire(client, "alice").json()
    autre = client.post("/sessions", json={"pseudonyme": "alice", "mot_de_passe": MDP}).json()
    corps = {"ancien": "mauvais-mot", "nouveau": "nouveau-mot-de-passe"}
    assert client.post("/moi/mot-de-passe", json=corps, headers=_entete(courante)).status_code == 401
    corps["ancien"] = MDP
    assert client.post("/moi/mot-de-passe", json=corps, headers=_entete(courante)).status_code == 204
    assert client.get("/moi", headers=_entete(courante)).status_code == 200     # cette session reste ouverte
    assert client.get("/moi", headers=_entete(autre)).status_code == 401        # les autres sont fermées
    assert client.post("/sessions", json={"pseudonyme": "alice", "mot_de_passe": MDP}).status_code == 401
    assert client.post("/sessions", json={"pseudonyme": "alice", "mot_de_passe": corps["nouveau"]}).status_code == 200


def test_session_expiree(client):
    session = _inscrire(client, "alice").json()
    comptes = client.app.state.comptes
    depart = comptes.horloge()
    comptes.horloge = lambda: depart + timedelta(hours=CONFIG["duree_session_h"], seconds=1)
    assert client.get("/moi", headers=_entete(session)).status_code == 401


def test_blocage_apres_trop_d_echecs(client):
    _inscrire(client, "alice")
    for _ in range(CONFIG["essais_max"]):
        assert client.post("/sessions", json={"pseudonyme": "alice", "mot_de_passe": "mauvais-mot"}).status_code == 401
    bloque = client.post("/sessions", json={"pseudonyme": "alice", "mot_de_passe": MDP})
    assert bloque.status_code == 429 and int(bloque.headers["Retry-After"]) > 0
    comptes = client.app.state.comptes
    depart = comptes.horloge()
    comptes.horloge = lambda: depart + timedelta(seconds=CONFIG["blocage_s"] + 1)
    assert client.post("/sessions", json={"pseudonyme": "alice", "mot_de_passe": MDP}).status_code == 200


# ---------- rien en clair
def test_ni_mot_de_passe_ni_jeton_conserves_en_clair(client):
    session = _inscrire(client, "alice").json()
    depot = client.app.state.comptes.depot
    compte = depot.compte("alice")
    assert MDP not in compte.hache and compte.hache.startswith("scrypt$")
    assert depot.session(session["jeton"]) is None
    assert depot.session(mots_de_passe.empreinte_jeton(session["jeton"])) is not None


def test_hache_verifie_et_resiste_a_une_alteration():
    hache = mots_de_passe.hacher(MDP, CONFIG["scrypt"])
    assert mots_de_passe.verifier(MDP, hache) and not mots_de_passe.verifier(MDP + "x", hache)
    assert hache != mots_de_passe.hacher(MDP, CONFIG["scrypt"])               # sel différent à chaque fois
    assert not mots_de_passe.verifier(MDP, hache[:-2] + "00") and not mots_de_passe.verifier(MDP, "illisible")
