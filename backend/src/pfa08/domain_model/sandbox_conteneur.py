"""Moteur d'exécution « conteneur » (E8.2, 20/12/2026) : même harnais, mêmes statuts et mêmes verdicts que sandbox.py,
mais le code de l'apprenant s'exécute dans un conteneur Docker jetable.

Réglages du conteneur (docs/plan_bac_a_sable_e8.md, § 4), lus dans configs/demonstrateur.yaml (bac_a_sable.conteneur) :
  * aucun réseau (--network none) ;
  * utilisateur sans droits, aucune capacité, pas d'élévation de privilèges ;
  * système de fichiers en lecture seule ; seul le dossier de travail (soumission, tests, harnais), créé vide pour
    cette exécution, est monté ; aucun dossier du dépôt ; /tmp en mémoire, de taille bornée ;
  * quotas : mémoire, processeurs, nombre de processus, taille des fichiers, temps processeur ;
  * fin d'exécution : arrêt du conteneur entier (docker kill), qui emporte tous ses processus (constats A et B).

Horloges : le harnais écrit l'heure du conteneur dans « debut », mais l'horloge de la machine virtuelle de Docker peut
différer de celle de l'hôte (mesure E8.1). Le début compté ici est donc l'heure de l'HÔTE à laquelle le fichier
« debut » apparaît ; la limite pédagogique gagne au plus le délai de scrutation et de synchronisation du dossier.
Si Docker ne répond pas, ou ne démarre pas le conteneur, le verdict est incident_technique (règle de B2).
Le démonstrateur n'utilise PAS ce moteur tant que l'encadrant n'a pas décidé la bascule (E8.6).
"""
from __future__ import annotations

import secrets
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from pfa08.domain_model.sandbox import HARNAIS, SCRUTATION_S, VERDICTS, ResultatExecution, _classer, _incident

DOSSIER_CONTENEUR = "/travail"


def commande_docker(config: dict, dossier: Path, nom: str, timeout_s: float, cpu_s: int, mem_mo: int) -> list[str]:
    """Ligne de commande « docker run » d'une exécution (config : section bac_a_sable.conteneur)."""
    taille = int(config["taille_fichier_max_o"])
    return [
        "docker", "run", "--rm", "-i", "--name", nom,
        "--network", "none",
        "--user", str(config["utilisateur"]), "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--read-only", "--tmpfs", f"/tmp:rw,noexec,size={int(config['taille_tmp_mo'])}m",
        "--memory", f"{mem_mo}m", "--memory-swap", f"{mem_mo}m", "--cpus", str(config["cpus"]),
        "--pids-limit", str(config["processus_max"]),
        "--ulimit", f"fsize={taille}:{taille}", "--ulimit", f"cpu={cpu_s}:{cpu_s}",
        "--mount", f"type=bind,source={dossier},target={DOSSIER_CONTENEUR}", "--workdir", DOSSIER_CONTENEUR,
        "--env", "PYTHONIOENCODING=utf-8", "--env", "PYTHONDONTWRITEBYTECODE=1",
        config["image"], "python", "-I", "harnais.py", repr(float(timeout_s)),
    ]


def _arreter(nom: str, delai_s: float) -> None:
    """Arrête le conteneur et tous ses processus ; --rm le supprime ensuite. Sans effet s'il est déjà arrêté."""
    subprocess.run(["docker", "kill", nom], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=delai_s)


def _attendre_debut(proc: subprocess.Popen, dossier: Path, marge_s: float) -> float | None:
    """Heure de l'HÔTE à laquelle « debut » apparaît (au plus marge_s), ou None si le code n'est pas atteint."""
    fin = time.monotonic() + marge_s
    while time.monotonic() < fin:
        if (dossier / "debut").exists():
            return time.time()
        if proc.poll() is not None:
            return time.time() if (dossier / "debut").exists() else None
        time.sleep(SCRUTATION_S)
    return time.time() if (dossier / "debut").exists() else None


def _executer(code: str, tests: str, dossier: Path, timeout_s: float, cpu_s: int, mem_mo: int, marge_s: float,
              config: dict) -> ResultatExecution:
    (dossier / "soumission.py").write_text(code, encoding="utf-8")
    (dossier / "tests.py").write_text(tests, encoding="utf-8")
    shutil.copyfile(HARNAIS, dossier / "harnais.py")
    jeton, nom = secrets.token_hex(16), f"pfa08-bac-{secrets.token_hex(6)}"
    delai_arret = float(config["delai_arret_s"])
    proc = subprocess.Popen(commande_docker(config, dossier, nom, timeout_s, cpu_s, mem_mo),
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            encoding="utf-8", errors="replace")
    try:
        proc.stdin.write(jeton + "\n")
        proc.stdin.close()
    except OSError:
        pass                                    # conteneur déjà terminé : classé plus bas
    debut = _attendre_debut(proc, dossier, marge_s)
    if debut is None and proc.poll() is None:
        _arreter(nom, delai_arret)
        stdout, stderr = proc.communicate(timeout=delai_arret)
        return _incident(f"code de l'apprenant non atteint après {marge_s} s (marge technique, conteneur)",
                         (stdout + stderr)[-2000:])
    reste = max(0.0, debut + timeout_s - time.time()) if debut is not None else 0.0
    try:
        stdout, stderr = proc.communicate(timeout=reste + SCRUTATION_S)
    except subprocess.TimeoutExpired:
        _arreter(nom, delai_arret)
        stdout, stderr = proc.communicate(timeout=delai_arret)
        return ResultatExecution(False, "timeout", (stdout + stderr)[-2000:],
                                 f"code de l'apprenant interrompu après {timeout_s} s (limite pédagogique, conteneur arrêté)")
    statut, detail = _classer(jeton, proc.returncode, stdout, debut)
    sortie = (stdout.replace(f"{jeton} {statut}", "") + stderr)[-2000:]
    if statut not in VERDICTS:
        return _incident(f"statut inattendu du harnais : {statut!r}", sortie)
    return ResultatExecution(statut == "ok", statut, sortie, detail)


def executer_conteneur(code: str, tests: str, config: dict, timeout_s: float = 5.0, cpu_s: int = 3,
                       mem_mo: int = 256, marge_s: float = 5.0) -> ResultatExecution:
    """Comme sandbox.executer, dans un conteneur jetable ; ne lève pas (toute exception devient un incident technique)."""
    try:
        compile(tests, "tests.py", "exec")
    except (SyntaxError, ValueError) as e:
        return ResultatExecution(False, "erreur_correcteur", "", f"tests de l'exercice non compilables : {e}")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            return _executer(code, tests, Path(tmp), timeout_s, cpu_s, mem_mo, marge_s, config)
    except Exception as e:                      # docker absent, démon arrêté, délai d'arrêt dépassé, etc.
        return _incident(f"exception du moteur conteneur : {type(e).__name__}: {e}")
