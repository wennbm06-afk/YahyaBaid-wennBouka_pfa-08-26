"""Choix du moteur du bac à sable (E8.2, 20/12/2026) : configuration, service et repli en incident technique.

Sans Docker : l'exécution est remplacée (monkeypatch). Vérifié : le démonstrateur reste sur le moteur « processus » ;
un moteur inconnu, ou « conteneur » sans réglages, est refusé au chargement ; le service appelle le moteur configuré ;
Docker absent donne incident_technique (aucune mise à jour BKT, règle de B2).
"""
import dataclasses
import subprocess

import pytest
import yaml

from pfa08.api.stockage import StockageMemoire
from pfa08.chemins import RACINE_BACKEND
from pfa08.domain_model.sandbox import ResultatExecution
from pfa08.domain_model.sandbox_conteneur import commande_docker, executer_conteneur
from pfa08.tuteur.service import LimitesBacASable, charger_tuteur

BAC = yaml.safe_load((RACINE_BACKEND / "configs/demonstrateur.yaml").read_text(encoding="utf-8"))["bac_a_sable"]


def test_demonstrateur_reste_sur_le_moteur_processus():
    assert BAC["moteur"] == "processus"
    assert charger_tuteur(StockageMemoire()).limites.moteur == "processus"


def test_moteur_invalide_refuse():
    with pytest.raises(ValueError):
        LimitesBacASable(5.0, 5.0, 3, 256, moteur="machine_virtuelle")
    with pytest.raises(ValueError):
        LimitesBacASable(5.0, 5.0, 3, 256, moteur="conteneur", conteneur=None)


def test_commande_docker_isole_le_conteneur(tmp_path):
    c = commande_docker(BAC["conteneur"], tmp_path, "pfa08-bac-essai", 5.0, 3, 256)
    texte = " ".join(c)
    for attendu in ("--network none", "--cap-drop ALL", "--read-only", "no-new-privileges", "--pids-limit",
                    f"--user {BAC['conteneur']['utilisateur']}", "--memory 256m", BAC["conteneur"]["image"]):
        assert attendu in texte, attendu
    assert sum(1 for a in c if a.startswith("type=bind")) == 1          # un seul montage : le dossier de travail


@pytest.mark.parametrize("moteur", ["processus", "conteneur"])
def test_service_appelle_le_moteur_configure(monkeypatch, moteur):
    appels = []
    resultat = ResultatExecution(True, "ok", "")
    monkeypatch.setattr("pfa08.tuteur.service.executer", lambda *a, **k: appels.append("processus") or resultat)
    monkeypatch.setattr("pfa08.tuteur.service.executer_conteneur", lambda *a, **k: appels.append("conteneur") or resultat)
    tuteur = charger_tuteur(StockageMemoire())
    tuteur.limites = dataclasses.replace(tuteur.limites, moteur=moteur, conteneur=BAC["conteneur"])
    tuteur.soumettre("alice", "EX-C05-01", "x = 1")
    assert appels == [moteur]


def test_docker_absent_donne_un_incident_technique(monkeypatch):
    def absent(*a, **k):
        raise FileNotFoundError("docker")
    monkeypatch.setattr(subprocess, "Popen", absent)
    r = executer_conteneur("x = 1", "assert x == 1", BAC["conteneur"])
    assert r.verdict == "incident_technique" and not r.pedagogique
