"""Exécution isolée d'un code Python d'apprenant contre les tests d'un exercice (R11), avec verdict attribué.

Garde-fous : processus séparé, interpréteur en mode isolé (-I), répertoire temporaire vide, limites de temps,
limites CPU / mémoire / taille de fichier (Linux, module resource), environnement minimal. Ce n'est pas un bac
à sable de niveau production (pas de conteneur ni de filtrage d'appels système) : isolation par processus
seulement ; le renforcement (conteneur sans réseau, utilisateur non privilégié, quotas) est prévu en E8.

S8, B2 (16/12/2026) : chaque exécution reçoit un verdict parmi cinq (VERDICTS), pour qu'un défaut du correcteur
ou de la machine ne soit plus compté comme une erreur de l'apprenant :
  * correct, incorrect, temps_depasse : verdicts pédagogiques, qui portent sur la réponse (mise à jour BKT) ;
  * erreur_correcteur : les tests de l'exercice ne se compilent pas (défaut de l'exercice) ;
  * incident_technique : verdict indéterminé (interpréteur qui ne démarre pas, délai de démarrage dépassé,
    processus tué par un signal extérieur, exception du bac à sable lui-même).
Les deux derniers ne disent rien de l'apprenant : le tuteur ne met pas l'estimation BKT à jour (tuteur/service.py).

Deux délais distincts (jusqu'au 15/12/2026, un seul délai de 5 s couvrait aussi le démarrage de l'interpréteur) :
  * limite pédagogique (timeout_s) : temps laissé au code de l'apprenant et aux tests, compté à partir du
    moment où le harnais commence à exécuter ce code (fichier « debut », harnais_correction.py) ;
  * marge technique (marge_s) : temps laissé à l'interpréteur pour démarrer et atteindre ce code ; au-delà,
    incident technique et non dépassement de temps de l'apprenant.
Limite connue : une machine chargée ralentit aussi le code de l'apprenant une fois démarré ; ce ralentissement-là
reste compté dans la limite pédagogique (il n'est pas séparable du code lui-même par cette mesure).
"""
from __future__ import annotations

import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

# Version du correcteur, enregistrée avec chaque incident : v1 = marqueur fixe et délai unique (S2 au 15/12/2026) ;
# v2 = harnais à jeton, deux délais, cinq verdicts (B2).
VERSION_CORRECTEUR = "correcteur-v2"
HARNAIS = Path(__file__).with_name("harnais_correction.py")
# Verdict attribué à chaque statut d'exécution.
VERDICTS = {"ok": "correct", "echec_test": "incorrect", "erreur": "incorrect", "timeout": "temps_depasse",
            "erreur_correcteur": "erreur_correcteur", "incident_technique": "incident_technique"}
# Verdicts qui portent sur la réponse de l'apprenant : seuls ceux-là mettent à jour l'estimation BKT.
VERDICTS_PEDAGOGIQUES = frozenset({"correct", "incorrect", "temps_depasse"})
# Intervalle de scrutation du fichier « debut » pendant le démarrage de l'interpréteur (s).
SCRUTATION_S = 0.02


@dataclass
class ResultatExecution:
    reussi: bool
    statut: str          # ok | echec_test | erreur | timeout | erreur_correcteur | incident_technique
    sortie: str          # fin de la sortie du processus ou cause de l'incident ; jamais renvoyée par l'API
    detail: str = ""     # cause attribuée, en clair (incidents et cas limites), pour le journal des incidents

    @property
    def verdict(self) -> str:
        """correct | incorrect | temps_depasse | erreur_correcteur | incident_technique."""
        return VERDICTS[self.statut]

    @property
    def pedagogique(self) -> bool:
        """Vrai si le verdict porte sur la réponse de l'apprenant (mise à jour BKT autorisée)."""
        return self.verdict in VERDICTS_PEDAGOGIQUES


def _limites(cpu_s: int, mem_mo: int):
    def appliquer():
        import resource
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s))
        resource.setrlimit(resource.RLIMIT_AS, (mem_mo * 2**20, mem_mo * 2**20))
        resource.setrlimit(resource.RLIMIT_FSIZE, (2**20, 2**20))
    return appliquer


def _incident(detail: str, sortie: str = "") -> ResultatExecution:
    return ResultatExecution(False, "incident_technique", sortie, detail)


def _lire_debut(dossier: Path) -> float | None:
    """Heure (time.time()) à laquelle le harnais a lancé le code de l'apprenant, ou None s'il ne l'a pas atteint."""
    try:
        return float((dossier / "debut").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _attendre_debut(proc: subprocess.Popen, dossier: Path, marge_s: float) -> float | None:
    """Attend que le harnais atteigne le code de l'apprenant (au plus marge_s) ; renvoie l'heure de début ou None."""
    fin = time.monotonic() + marge_s
    while time.monotonic() < fin:
        debut = _lire_debut(dossier)
        if debut is not None or proc.poll() is not None:
            return debut if debut is not None else _lire_debut(dossier)
        time.sleep(SCRUTATION_S)
    return _lire_debut(dossier)


def _classer(jeton: str, code_retour: int, stdout: str, debut: float | None) -> tuple[str, str]:
    """Statut et détail d'un processus terminé de lui-même (ni délai dépassé, ni exception du parent)."""
    for ligne in reversed(stdout.splitlines()):
        if ligne.startswith(jeton + " "):
            return ligne[len(jeton) + 1:].strip(), ""
    # Aucune ligne de statut : le harnais n'est pas allé jusqu'au bout.
    if code_retour < 0:                                            # tué par un signal (Linux)
        if code_retour == -getattr(signal, "SIGXCPU", 0) and debut is not None:
            return "timeout", "limite de temps processeur atteinte pendant le code de l'apprenant"
        return "incident_technique", f"processus tué par le signal {-code_retour}"
    if debut is not None:
        # Sortie brutale pendant le code de l'apprenant (os._exit, plantage provoqué) : imputable à la réponse.
        return "erreur", f"sortie anormale (code {code_retour}) pendant l'exécution du code de l'apprenant"
    return "incident_technique", f"le harnais s'est arrêté (code {code_retour}) avant le code de l'apprenant"


def _executer(code: str, tests: str, dossier: Path, timeout_s: float, cpu_s: int, mem_mo: int,
              marge_s: float) -> ResultatExecution:
    (dossier / "soumission.py").write_text(code, encoding="utf-8")
    (dossier / "tests.py").write_text(tests, encoding="utf-8")
    shutil.copyfile(HARNAIS, dossier / "harnais.py")
    jeton = secrets.token_hex(16)
    proc = subprocess.Popen([sys.executable, "-I", "harnais.py", repr(float(timeout_s))], cwd=dossier,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            encoding="utf-8", errors="replace", env={"PYTHONIOENCODING": "utf-8"},
                            preexec_fn=_limites(cpu_s, mem_mo) if sys.platform.startswith("linux") else None)
    try:
        proc.stdin.write(jeton + "\n")
        proc.stdin.close()
    except OSError:
        pass                                    # harnais déjà terminé : classé plus bas
    debut = _attendre_debut(proc, dossier, marge_s)
    if debut is None and proc.poll() is None:
        proc.kill()
        stdout, stderr = proc.communicate()
        return _incident(f"code de l'apprenant non atteint après {marge_s} s (marge technique)",
                         (stdout + stderr)[-2000:])
    reste = max(0.0, debut + timeout_s - time.time()) if debut is not None else 0.0
    try:
        stdout, stderr = proc.communicate(timeout=reste + SCRUTATION_S)
    except subprocess.TimeoutExpired:
        proc.kill()
        stdout, stderr = proc.communicate()
        return ResultatExecution(False, "timeout", (stdout + stderr)[-2000:],
                                 f"code de l'apprenant interrompu après {timeout_s} s (limite pédagogique)")
    statut, detail = _classer(jeton, proc.returncode, stdout, debut)
    sortie = (stdout.replace(f"{jeton} {statut}", "") + stderr)[-2000:]
    if statut not in VERDICTS:
        return _incident(f"statut inattendu du harnais : {statut!r}", sortie)
    return ResultatExecution(statut == "ok", statut, sortie, detail)


def executer(code: str, tests: str, timeout_s: float = 5.0, cpu_s: int = 3, mem_mo: int = 256,
             marge_s: float = 5.0) -> ResultatExecution:
    """Exécute le code de l'apprenant puis les tests dans un sous-processus et attribue un verdict.

    Paramètres : timeout_s, limite pédagogique (s) ; cpu_s et mem_mo, limites Linux ; marge_s, marge technique
        de démarrage (s). Valeurs par défaut identiques à configs/demonstrateur.yaml (section bac_a_sable).
    Renvoie : ResultatExecution ; ne lève pas : toute exception du bac à sable lui-même devient un incident technique.
    """
    try:
        compile(tests, "tests.py", "exec")
    except (SyntaxError, ValueError) as e:
        return ResultatExecution(False, "erreur_correcteur", "", f"tests de l'exercice non compilables : {e}")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            return _executer(code, tests, Path(tmp), timeout_s, cpu_s, mem_mo, marge_s)
    except Exception as e:                      # OSError au lancement, répertoire temporaire, etc.
        return _incident(f"exception du bac à sable : {type(e).__name__}: {e}")
