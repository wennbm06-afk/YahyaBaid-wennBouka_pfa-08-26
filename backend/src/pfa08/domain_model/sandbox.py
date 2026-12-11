"""Exécution isolée d'un code Python d'apprenant contre les tests d'un exercice (R11).

Garde-fous : processus séparé, interpréteur en mode isolé (-I), répertoire temporaire vide,
limite de temps (timeout), limites CPU / mémoire / taille de fichier (Linux, module resource),
environnement minimal. Ce n'est pas un bac à sable de niveau production (pas de conteneur ni de
filtrage d'appels système) : pour une ouverture à de vrais apprenants, prévoir un conteneur
sans réseau (ex. Docker --network none) — décision consignée dans docs/journal_decisions.md.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ResultatExecution:
    reussi: bool
    statut: str          # ok | echec_test | erreur | timeout
    sortie: str


def _limites(cpu_s: int, mem_mo: int):
    def appliquer():
        import resource
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s))
        resource.setrlimit(resource.RLIMIT_AS, (mem_mo * 2**20, mem_mo * 2**20))
        resource.setrlimit(resource.RLIMIT_FSIZE, (2**20, 2**20))
    return appliquer


def executer(code: str, tests: str, timeout_s: float = 5.0, cpu_s: int = 3, mem_mo: int = 256) -> ResultatExecution:
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "soumission.py"
        script.write_text(code + "\n\n" + tests + "\nprint('__TOUS_LES_TESTS_PASSENT__')\n", encoding="utf-8")
        try:
            r = subprocess.run([sys.executable, "-I", str(script)], cwd=tmp, capture_output=True, text=True,
                               timeout=timeout_s, env={"PYTHONIOENCODING": "utf-8"},
                               preexec_fn=_limites(cpu_s, mem_mo) if sys.platform.startswith("linux") else None)
        except subprocess.TimeoutExpired:
            return ResultatExecution(False, "timeout", "")
    sortie = (r.stdout + r.stderr)[-2000:]
    if r.returncode == 0 and "__TOUS_LES_TESTS_PASSENT__" in r.stdout:
        return ResultatExecution(True, "ok", sortie)
    if "AssertionError" in r.stderr:
        return ResultatExecution(False, "echec_test", sortie)
    return ResultatExecution(False, "erreur", sortie)
