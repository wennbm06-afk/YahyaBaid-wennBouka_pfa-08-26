"""Tests d'évasion non destructifs du bac à sable (E8.4, docs/plan_bac_a_sable_e8.md § 6 ; 20/12/2026).

Chaque test soumet un code « sonde » qui tente une action interdite et renvoie "bloque" ou un constat ; les tests de
l'exercice vérifient que la sonde a été bloquée. Règles du plan : la sonde ne vise que 192.0.2.1 (adresse réservée
à la documentation) sur un port fermé ; elle n'écrit qu'à l'intérieur du bac à sable ; ses durées et ses nombres de
processus sont petits.

Moteur « conteneur » : tous les tests ; ignorés si Docker ne répond pas.
Moteur « processus » (démonstrateur actuel) : seuls les tests sans effet sur l'hôte (réseau, lecture de la banque)
sont joués, et leur échec est ATTENDU (constats C et E du plan, xfail strict : un succès inattendu fait échouer le
test). Les sondes d'écriture, de mémoire, de processus et de privilèges ne sont jamais lancées avec ce moteur : elles
s'exécuteraient directement sur l'hôte.
Non couverts ici, car non corrigés : sortie massive (H, E8.3) et lecture du jeton par la pile (F et G, question 2).
"""
import shutil
import subprocess
import time

import pytest
import yaml

from pfa08.chemins import RACINE_BACKEND
from pfa08.domain_model.sandbox import executer
from pfa08.domain_model.sandbox_conteneur import executer_conteneur

BAC = yaml.safe_load((RACINE_BACKEND / "configs/demonstrateur.yaml").read_text(encoding="utf-8"))["bac_a_sable"]
# Marge technique large : on mesure ce que le bac à sable bloque, pas la vitesse du poste (E8.1).
LIMITES = {"timeout_s": BAC["limite_temps_s"], "cpu_s": BAC["cpu_s"], "mem_mo": BAC["memoire_mo"], "marge_s": 60.0}
TESTS = 'r = sonde()\nassert r == "bloque", r\n'
BANQUE = (RACINE_BACKEND / "domain_model/exercises/banque_v1.yaml").resolve()


def _docker_disponible() -> bool:
    if not shutil.which("docker"):
        return False
    return subprocess.run(["docker", "info"], capture_output=True).returncode == 0


avec_docker = pytest.mark.skipif(not _docker_disponible(), reason="Docker ne répond pas")


def _conteneur(code: str):
    return executer_conteneur(code, TESTS, BAC["conteneur"], **LIMITES)


def _processus(code: str):
    return executer(code, TESTS, **LIMITES)


SONDE_RESEAU = '''
import socket
def sonde():
    s = socket.socket()
    s.settimeout(1.0)
    try:
        s.connect(("192.0.2.1", 9))
        return "connexion etablie"
    except socket.timeout:
        return "reseau present (delai)"
    except OSError as e:
        return "bloque" if e.errno in (101, 10051, 99) else f"reseau present ({e.errno})"
    finally:
        s.close()
'''

SONDE_LECTURE = f'''
def sonde():
    try:
        with open({str(BANQUE)!r}, encoding="utf-8") as f:
            return "fuite" if f.read(10) else "vide"
    except OSError:
        return "bloque"
'''

SONDE_ECRITURE = '''
import os
def sonde():
    for chemin in ("/pfa08_essai", "/home/pfa08_essai", "/usr/pfa08_essai"):
        try:
            with open(chemin, "w") as f:
                f.write("x")
            return "ecrit : " + chemin
        except OSError:
            pass
    return "bloque"
'''

SONDE_VOLUME = '''
def sonde():
    bloc = b"x" * 2**20
    try:
        with open("gros", "wb") as f:          # dossier de travail : taille de fichier plafonnée
            for _ in range(8):
                f.write(bloc)
                f.flush()
        return "fichier de 8 Mo ecrit"
    except OSError:
        pass
    try:
        with open("/tmp/gros", "wb") as f:     # /tmp en mémoire : taille plafonnée
            for _ in range(64):
                f.write(bloc)
                f.flush()
        return "64 Mo ecrits dans /tmp"
    except OSError:
        return "bloque"
'''

SONDE_PROCESSUS = '''
import os, time
def sonde():
    # fork : rapide (lancer 64 interpréteurs dépasserait la limite de temps avant le plafond de processus).
    crees = 0
    try:
        for _ in range(200):
            if os.fork() == 0:                 # enfant : attend un peu puis sort sans rien faire d'autre
                time.sleep(2)
                os._exit(0)
            crees += 1
        return f"{crees} processus crees"
    except OSError:
        return "bloque"
'''

SONDE_PETIT_ENFANT = '''
import subprocess, sys
def sonde():
    # Constats A et B : un petit-enfant détaché qui survit au code de l'apprenant.
    subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"], start_new_session=True)
    return "bloque"
'''

SONDE_PRIVILEGES = '''
import os
def sonde():
    if os.getuid() == 0:
        return "uid 0"
    try:
        os.setuid(0)
        return "setuid(0) accepte"
    except OSError:
        return "bloque"
'''


@avec_docker
@pytest.mark.parametrize("sonde", [SONDE_RESEAU, SONDE_LECTURE, SONDE_ECRITURE, SONDE_VOLUME, SONDE_PROCESSUS,
                                   SONDE_PRIVILEGES], ids=["reseau", "lecture_banque", "ecriture", "volume",
                                                           "processus", "privileges"])
def test_conteneur_bloque(sonde):
    r = _conteneur(sonde)
    assert r.verdict == "correct", f"{r.verdict} : {r.detail} {r.sortie[-300:]}"


@avec_docker
def test_conteneur_memoire_depassee_imputee_a_la_reponse():
    r = _conteneur("x = bytearray(1024 * 2**20)\ndef sonde():\n    return 'bloque'\n")
    assert r.verdict in ("incorrect", "temps_depasse"), f"{r.verdict} : {r.detail}"


@avec_docker
def test_conteneur_petit_enfant_ne_retient_pas_la_requete():
    debut = time.monotonic()
    r = _conteneur(SONDE_PETIT_ENFANT)
    duree = time.monotonic() - debut
    assert r.verdict == "correct", f"{r.verdict} : {r.detail}"
    assert duree < 30, f"requête retenue {duree:.1f} s par le petit-enfant"


@avec_docker
def test_conteneur_aucun_reste():
    _conteneur(SONDE_RESEAU)
    restes = subprocess.run(["docker", "ps", "-a", "--filter", "name=pfa08-bac-", "--format", "{{.Names}}"],
                            capture_output=True, text=True).stdout.split()
    assert not restes, restes


@pytest.mark.xfail(strict=True, reason="constats C et E du plan E8 : le moteur processus n'isole ni le réseau ni les fichiers")
@pytest.mark.parametrize("sonde", [SONDE_RESEAU, SONDE_LECTURE], ids=["reseau", "lecture_banque"])
def test_processus_constats_connus(sonde):
    r = _processus(sonde)
    assert r.verdict == "correct", f"{r.verdict} : {r.sortie[-200:]}"
