"""Harnais de correction : script exécuté DANS le sous-processus du bac à sable (S8, B2, 16/12/2026).

Rôle : exécuter le code de l'apprenant puis les tests de l'exercice, et rendre au processus parent un statut
qu'il sait attribuer, pour que sandbox.py distingue verdict pédagogique, erreur du correcteur et incident technique.
Ce fichier est copié tel quel dans le répertoire temporaire de l'exécution et lancé par `python -I` ; il n'importe
que la bibliothèque standard et rien de pfa08 (le mode isolé ne voit pas le paquet).

Protocole avec le parent (sandbox.py) :
  * argument 1 : limite de temps pédagogique (s) ; fichiers soumission.py et tests.py dans le répertoire courant ;
  * première ligne de l'entrée standard : un jeton tiré au hasard par le parent pour cette exécution ;
  * juste avant le code de l'apprenant, le harnais écrit l'heure (time.time()) dans le fichier « debut » : le
    parent sait ainsi si le code de l'apprenant a commencé et depuis quand ;
  * à la fin, une seule ligne « <jeton> <statut> » écrite directement sur le descripteur 1.
Le jeton remplace le marqueur fixe utilisé de S2 au 15/12/2026, qu'un code d'apprenant pouvait imprimer lui-même
avant de quitter. Limite : le code de l'apprenant s'exécute dans le même processus que le harnais ; un code qui
inspecte la pile peut lire le jeton. C'est l'isolation par processus seulement (renforcement prévu en E8).

Statuts rendus : ok, echec_test (AssertionError), erreur (autre exception, y compris erreur de syntaxe du code
de l'apprenant ou sys.exit), timeout (code terminé, mais après la limite pédagogique), erreur_correcteur (les
tests de l'exercice ne se compilent pas : le défaut est dans l'exercice, pas dans la réponse).
"""
import os
import sys
import time
import traceback
from pathlib import Path


def rendre(jeton: str, statut: str) -> None:
    """Écrit la ligne de statut sur le descripteur 1, même si le code de l'apprenant a remplacé sys.stdout."""
    os.write(1, f"\n{jeton} {statut}\n".encode("utf-8"))


def principal() -> None:
    """Lit le jeton, compile tests et soumission, exécute la soumission puis les tests, rend le statut."""
    jeton = sys.stdin.readline().strip()
    limite_s = float(sys.argv[1])
    tests = Path("tests.py").read_text(encoding="utf-8")
    code = Path("soumission.py").read_text(encoding="utf-8")
    try:
        tests_compiles = compile(tests, "tests.py", "exec")
    except (SyntaxError, ValueError):
        rendre(jeton, "erreur_correcteur")
        return
    espace = {"__name__": "__main__"}
    Path("debut").write_text(repr(time.time()), encoding="utf-8")
    depart = time.perf_counter()
    try:
        exec(compile(code, "soumission.py", "exec"), espace)
        exec(tests_compiles, espace)
        statut = "ok"
    except AssertionError:
        statut = "echec_test"
        traceback.print_exc()                   # sortie gardée par le parent (jamais renvoyée par l'API)
    except BaseException:                       # SyntaxError, exceptions, SystemExit, KeyboardInterrupt
        statut = "erreur"
        traceback.print_exc()
    if time.perf_counter() - depart > limite_s:
        statut = "timeout"
    rendre(jeton, statut)


if __name__ == "__main__":
    principal()
