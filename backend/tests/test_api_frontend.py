"""Tests des routes et réglages ajoutés pour l'interface apprenant (étape 3, journal du 11/12/2026).

GET /competences, GET /exercices, GET /exercices/{id} (jamais de tests ni de solution), CORS limité à l'origine
du frontend, limites du bac à sable lues dans configs/demonstrateur.yaml.
"""
import pytest
import yaml

pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from pfa08.api.app import creer_app  # noqa: E402
from pfa08.api.stockage import StockageMemoire  # noqa: E402
from pfa08.chemins import RACINE_BACKEND
from pfa08.tuteur.banque import charger_banque_demonstrateur  # noqa: E402
from rejeu_incident import poster_stable  # noqa: E402  (relance après un incident technique du poste)

CONFIG = yaml.safe_load((RACINE_BACKEND / "configs/demonstrateur.yaml").read_text(encoding="utf-8"))
BANQUE = charger_banque_demonstrateur()  # toute la banque (v0 + v1, 13/12/2026) : aucune solution ne doit fuiter
APP = creer_app(StockageMemoire())
client = TestClient(APP)
ORIGINE_FRONTEND = CONFIG["cors"]["origines_autorisees"][0]


def _sans_secret(texte: str) -> None:
    """Vérifie qu'aucune solution ni aucun test de la banque n'apparaît dans une réponse brute."""
    for e in BANQUE:
        assert e["solution"].strip() not in texte
        assert e["tests"].strip() not in texte
    assert '"tests"' not in texte and '"solution"' not in texte


def test_competences_noyau_noms_prerequis():
    r = client.get("/competences")
    assert r.status_code == 200
    d = r.json()
    assert len(d["competences"]) == 20 and sum(c["noyau"] for c in d["competences"]) == 15
    c05 = next(c for c in d["competences"] if c["id"] == "C05")
    assert c05["nom"] and {"source": "C03", "type": "obligatoire", "statut": "propose", "bloquant": False} in c05["prerequis"]
    assert d["seuil_maitrise"] == 0.95 and d["maitrise_initiale"] == 0.2      # K_ref (configs/recommandation.yaml)


def test_exercice_par_identifiant_sans_tests_ni_solution():
    r = client.get("/exercices/EX-C05-01")
    assert r.status_code == 200
    assert set(r.json()) == {"id", "competence", "prerequis_mobilises", "difficulte", "type", "enonce"}
    assert r.json()["difficulte"] == 1 and r.json()["competence"] == "C05"
    _sans_secret(r.text)


def test_exercice_inconnu_404():
    assert client.get("/exercices/INCONNU").status_code == 404


def test_liste_des_exercices_et_filtre_par_competence():
    tous = client.get("/exercices")
    assert tous.status_code == 200 and len(tous.json()) == len(BANQUE)
    _sans_secret(tous.text)
    c05 = client.get("/exercices?competence=C05").json()
    assert [e["id"] for e in c05] == ["EX-C05-01", "EX-C05-02", "EX-C05-03"]   # v0 puis banque_v1 (13/12/2026)
    assert client.get("/exercices?competence=C10").json() == []           # compétence hors noyau, sans exercice
    assert client.get("/exercices?competence=C99").status_code == 404     # compétence inconnue


def test_cors_autorise_le_frontend_seulement():
    ok = client.get("/sante", headers={"Origin": ORIGINE_FRONTEND})
    assert ok.headers.get("access-control-allow-origin") == ORIGINE_FRONTEND
    autre = client.get("/sante", headers={"Origin": "http://site-tiers.example"})
    assert "access-control-allow-origin" not in autre.headers
    pre = client.options("/interactions", headers={"Origin": ORIGINE_FRONTEND, "Access-Control-Request-Method": "POST",
                                                   "Access-Control-Request-Headers": "content-type"})
    assert pre.status_code == 200 and pre.headers.get("access-control-allow-origin") == ORIGINE_FRONTEND


def test_titre_version_et_limites_lus_en_configuration():
    assert APP.title == CONFIG["application"]["titre"] and APP.version == CONFIG["application"]["version"]
    limites = APP.state.tuteur.limites
    # B2 (16/12/2026) : le délai unique delai_s est séparé en limite pédagogique et marge technique.
    # E8 (20/12/2026) : la section porte aussi moteur et conteneur ; les clés sont donc nommées.
    bac = CONFIG["bac_a_sable"]
    assert (limites.limite_temps_s, limites.marge_technique_s, limites.cpu_s, limites.memoire_mo) == \
        (bac["limite_temps_s"], bac["marge_technique_s"], bac["cpu_s"], bac["memoire_mo"])
    assert limites.moteur == bac["moteur"] == "processus"


def test_limites_du_bac_a_sable_transmises_a_l_execution(monkeypatch):
    vus = {}

    def executer_espion(code, tests, timeout_s, cpu_s, mem_mo, marge_s):
        vus.update(timeout_s=timeout_s, cpu_s=cpu_s, mem_mo=mem_mo, marge_s=marge_s)
        from pfa08.domain_model.sandbox import ResultatExecution
        return ResultatExecution(True, "ok", "")

    monkeypatch.setattr("pfa08.tuteur.service.executer", executer_espion)
    r = client.post("/interactions", json={"apprenant_id": "espion", "exercice_id": "EX-C05-01", "code": "x = 1"})
    assert r.status_code == 200
    b = CONFIG["bac_a_sable"]
    assert vus == {"timeout_s": b["limite_temps_s"], "cpu_s": b["cpu_s"], "mem_mo": b["memoire_mo"],
                   "marge_s": b["marge_technique_s"]}


class _StockageEspion(StockageMemoire):
    """Stockage en mémoire qui compte les recommandations enregistrées (StockageMemoire n'en garde aucune)."""

    def __init__(self) -> None:
        super().__init__()
        self.recommandations: list[tuple[str, str]] = []

    def enregistrer_recommandation(self, apprenant: str, exercice_id: str, politique: str, score: float,
                                   justification: dict) -> None:
        self.recommandations.append((apprenant, exercice_id))


@pytest.mark.parametrize("politique", ["P0", "P1", "P2"])
def test_apercu_meme_resultat_sans_enregistrer(politique):
    """L'aperçu renvoie exactement la recommandation de la route principale, mais n'écrit rien (journal du 12/12)."""
    espion = _StockageEspion()
    c = TestClient(creer_app(espion))
    apercu = c.get(f"/recommandations/a1/apercu?politique={politique}")
    assert apercu.status_code == 200 and espion.recommandations == []
    principale = c.get(f"/recommandations/a1?politique={politique}")
    assert principale.json() == apercu.json()
    assert espion.recommandations == [("a1", apercu.json()["exercice_id"])]


def test_apercu_refuse_les_anciens_noms():
    assert client.get("/recommandations/a1/apercu?politique=R2").status_code == 422


# ---------- B1 (16/12/2026) : décision du tuteur renvoyée par l'API, distincte de l'estimation BKT
def test_decision_du_tuteur_distincte_de_l_estimation():
    solution = next(e["solution"] for e in BANQUE if e["id"] == "EX-C05-01")
    decisions, estimations = [], []
    for _ in range(3):
        r = poster_stable(client, {"apprenant_id": "b1_decision", "exercice_id": "EX-C05-01", "code": solution})
        assert r.status_code == 200
        decisions.append(r.json()["declaree_maitrisee"])
        estimations.append(r.json()["maitrise"]["l_prior_suivant"])
    # Règle de K_ref (seuil 0,95 sur l'estimation exacte) : non déclarée tant que l'estimation est sous le seuil.
    assert decisions == [e >= 0.95 for e in estimations] and decisions[0] is False
    etat = client.get("/etat/b1_decision").json()
    assert etat["declarees_maitrisees"] == (["C05"] if decisions[-1] else [])


def test_apprenant_neuf_aucune_decision():
    assert client.get("/etat/b1_inconnu").json()["declarees_maitrisees"] == []
