"""Tests de l'archive autonome et des contrôles du rejeu (S8, étape A4 ; pfa08/rejeu/).

Ils vérifient que les contrôles DÉTECTENT ce qu'ils doivent détecter : un contrôle qui ne signale jamais rien
ne prouverait rien. L'archive testée est celle du commit courant du dépôt (git archive, quelques secondes).
"""
import json
import subprocess
import zipfile

import pytest
import yaml

from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET
from pfa08.rejeu.archive import INVENTAIRE, ArchiveRefusee, controler_niveau_1, creer_archive
from pfa08.rejeu.comparaison import comparer_dossiers, comparer_valeurs
from pfa08.rejeu.instantane import comparer_instantanes

CONFIG = yaml.safe_load((RACINE_BACKEND / "configs/rejeu.yaml").read_text(encoding="utf-8"))
N1 = CONFIG["niveau_1"]
HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE_PROJET, capture_output=True, text=True).stdout.strip()


@pytest.fixture(scope="module")
def archive(tmp_path_factory):
    return creer_archive(RACINE_PROJET, HEAD, tmp_path_factory.mktemp("archive"), "lisezmoi de test\n")


# ---------- archive et niveau 1
def test_commit_abrege_refuse(tmp_path):
    with pytest.raises(ArchiveRefusee):
        creer_archive(RACINE_PROJET, HEAD[:7], tmp_path, "")


def test_commit_inconnu_refuse(tmp_path):
    with pytest.raises(ArchiveRefusee):
        creer_archive(RACINE_PROJET, "0" * 40, tmp_path, "")


def test_archive_integre_et_complete(archive):
    r = controler_niveau_1(archive, N1["historique"], N1["correspondance_chemins"])
    assert r.integre and r.fichiers > 0
    with zipfile.ZipFile(archive) as z:
        noms = set(z.namelist())
    for indispensable in ("backend/requirements-lock.txt", "frontend/package-lock.json", "VERSIONS.txt",
                          "LISEZMOI_ARCHIVE.md", INVENTAIRE, N1["historique"]):
        assert indispensable in noms


def test_fichier_altere_detecte(archive, tmp_path):
    alteree = tmp_path / "alteree.zip"
    with zipfile.ZipFile(archive) as source, zipfile.ZipFile(alteree, "w") as cible:
        for info in source.infolist():
            octets = source.read(info)
            if info.filename == "README.md":
                octets += b"\nmodification"
            cible.writestr(info, octets)
        cible.writestr("fichier_ajoute.txt", "x")
    r = controler_niveau_1(alteree, N1["historique"], N1["correspondance_chemins"])
    assert "empreinte différente de l'inventaire : README.md" in r.anomalies_integrite
    assert "fichier hors inventaire : fichier_ajoute.txt" in r.anomalies_integrite


def test_historique_traduit_les_chemins_deplaces(archive):
    r = controler_niveau_1(archive, N1["historique"], N1["correspondance_chemins"])
    par_fichier = {h["fichier_historique"]: h for h in r.historique}
    assert par_fichier["domain_model/prerequis.yaml"]["fichier_archive"] == "backend/domain_model/prerequis.yaml"
    assert par_fichier["data/processed/interactions.csv"]["etat"].startswith("absent")


# ---------- niveau 2
def test_tolerance_numerique_et_cles_ignorees():
    a = {"auc": 0.81234, "duree_s": 300, "noms": ["x", "y"]}
    assert comparer_valeurs(a, {"auc": 0.81239, "duree_s": 999, "noms": ["x", "y"]}, 1e-4, {"duree_s"}) == []
    assert comparer_valeurs(a, {"auc": 0.8125, "duree_s": 300, "noms": ["x", "y"]}, 1e-4, set())
    assert comparer_valeurs(a, {"auc": 0.81234, "duree_s": 300, "noms": ["x", "z"]}, 1e-4, set())


def test_comparaison_de_dossiers(tmp_path):
    ref, reg = tmp_path / "ref", tmp_path / "reg"
    for d in (ref, reg):
        (d / "reports/s5").mkdir(parents=True)
        (d / "reports/rejeu").mkdir(parents=True)
    (ref / "reports/s5/a.json").write_text(json.dumps({"v": 1.0}))
    (reg / "reports/s5/a.json").write_text(json.dumps({"v": 1.0 + 1e-12}))           # dans la tolérance
    (ref / "reports/s5/b.csv").write_text("x,y\n1,2\n")                               # absent après rejeu
    (ref / "reports/rejeu/journal.txt").write_text("horodaté")                        # exclu
    (ref / "reports/nouveau.json").write_text("{}")                                    # sans règle
    ecarts, sans_regle, compares = comparer_dossiers(ref, reg, CONFIG["regeneration"])
    assert compares == 2
    assert [(e.fichier, e.detail) for e in ecarts] == [("reports/s5/b.csv", "absent du dossier régénéré")]
    assert sans_regle == ["reports/nouveau.json"]


def test_regles_fixees_avant_regeneration_couvrent_les_rapports_versionnes():
    from pfa08.rejeu.comparaison import regle_de
    versionnes = subprocess.run(["git", "ls-files", "reports", "data"], cwd=RACINE_PROJET,
                                capture_output=True, text=True).stdout.split()
    assert [f for f in versionnes if regle_de(f, CONFIG["regeneration"]["regles"]) is None] == []


# ---------- instantané de l'API
def test_comparaison_d_instantanes_detecte_un_ecart():
    ref = [{"n": 1, "methode": "GET", "chemin": "/sante", "corps": None, "statut_http": 200, "reponse": {"statut": "ok"}}]
    assert comparer_instantanes(ref, ref, {}, {}) == []
    autre = [{**ref[0], "reponse": {"statut": "ko"}}]
    assert comparer_instantanes(ref, autre, {}, {}) == ["appel 1 GET /sante : réponse différente"]
    assert comparer_instantanes(ref, [{**ref[0], "statut_http": 500}], {}, {"a": 1})[-1] == "schéma OpenAPI différent"


def test_neutralisation_des_champs_variables():
    from pfa08.rejeu.instantane import VALEUR_VARIABLE, neutraliser
    contenu = {"reponses": [{"horodatage": "2026-12-24T10:00:00", "code": "x = 0"}], "horodatage": None}
    assert neutraliser(contenu, frozenset({"horodatage"})) == {
        "reponses": [{"horodatage": VALEUR_VARIABLE, "code": "x = 0"}], "horodatage": None}   # None reste visible
    assert neutraliser(contenu, frozenset()) == contenu


def test_instantane_versionne_complet():
    instantane = json.loads((RACINE_PROJET / CONFIG["api"]["instantane"]).read_text(encoding="utf-8"))
    appels = yaml.safe_load((RACINE_PROJET / CONFIG["api"]["appels"]).read_text(encoding="utf-8"))["appels"]
    # 38 jusqu'au 16/12/2026 ; + 4 POST /recommandations (B3) ; + 4 POST /aide (RAG-4) ; + 3 pour GET /historique (RAG-9 bis)
    assert len(instantane) == len(appels) == 49
    assert (RACINE_PROJET / CONFIG["api"]["openapi"]).is_file()
