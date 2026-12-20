"""Réglage et évaluation du RAG, temps 1, sur le jeu figé evaluation_rag/jeu_v1.yaml.

Usage (depuis backend/) :
  python scripts/evaluer_rag.py regler     partie « réglage » seulement : seuil d'abstention choisi par la règle de
                                           configs/rag.yaml ; écrit reports/rag/reglage.json (RAG-3)
  python scripts/evaluer_rag.py tester     partie « test » : mesure finale avec le seuil inscrit dans configs/rag.yaml ;
                                           refuse si ce seuil n'est pas fixé ; écrit reports/rag/test.json (RAG-5)
Le jeu est contrôlé par son empreinte SHA-256 (inscrite au journal du 20/12/2026) : un jeu modifié est refusé.
Les solutions et tests de la banque du démonstrateur servent de textes protégés au garde-fou.
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # backend/src : paquet pfa08
from pfa08.chemins import RACINE_BACKEND, RACINE_PROJET  # noqa: E402
from pfa08.evaluation.rag import evaluer_questions, mesures, regler  # noqa: E402
from pfa08.tuteur.banque import charger_banque_demonstrateur  # noqa: E402
from pfa08.tutoring.corpus import lire_config  # noqa: E402
from pfa08.tutoring.reponse import AssistantAide  # noqa: E402

JEU = RACINE_BACKEND / "evaluation_rag/jeu_v1.yaml"
EMPREINTE_JEU = "134f3dd5357d7dbfef10a1661cf25b5ae7527b2eb72bd8ff1fa20cd171b399da"
SORTIE = RACINE_PROJET / "reports/rag"


def _jeu() -> dict:
    octets = JEU.read_bytes()
    if hashlib.sha256(octets).hexdigest() != EMPREINTE_JEU:
        sys.exit("jeu d'évaluation modifié : empreinte différente de celle du journal (créer une v2 datée)")
    return yaml.safe_load(octets.decode("utf-8"))


def _proteges() -> list[str]:
    return [e[c] for e in charger_banque_demonstrateur() for c in ("solution", "tests") if e.get(c)]


def _ecrire(nom: str, contenu: dict) -> None:
    SORTIE.mkdir(parents=True, exist_ok=True)
    contenu = {"date_execution_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "jeu": "jeu-rag-v1", "empreinte_jeu": EMPREINTE_JEU, **contenu}
    (SORTIE / nom).write_text(json.dumps(contenu, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"écrit : {SORTIE / nom}")


def principal(commande: str) -> int:
    config, jeu, proteges = lire_config(), _jeu(), _proteges()
    if commande == "regler":
        resultat = regler(config, jeu, proteges)
        for g in resultat["grille"]:
            print(f"seuil {g['seuil']:.2f} : succès {g['succes_corpus']:.3f}, abstention correcte "
                  f"{g['abstention_correcte']:.3f}, exactitude équilibrée {g['exactitude_equilibree']:.3f}")
        print(f"seuil choisi : {resultat['seuil_choisi']}")
        _ecrire("reglage.json", resultat)
        return 0
    if commande == "tester":
        assistant = AssistantAide(config, textes_proteges=proteges)      # lève si le seuil n'est pas fixé
        lignes = evaluer_questions(assistant, [q for q in jeu["questions"] if q["partie"] == "test"])
        resultat = {"partie": "test", "seuil": assistant.seuil, "mesures": mesures(lignes), "questions": lignes}
        print(json.dumps(resultat["mesures"], ensure_ascii=False, indent=2))
        _ecrire("test.json", resultat)
        return 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1] if len(sys.argv) == 2 else ""))
