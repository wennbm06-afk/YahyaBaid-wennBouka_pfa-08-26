"""Réglage et évaluation du RAG, temps 1, sur un jeu figé (evaluation_rag/jeu_v1.yaml ou jeu_v2.yaml).

Usage (depuis backend/) :
  python scripts/evaluer_rag.py regler JEU   partie « réglage » seulement : configuration choisie par la règle de
                                             configs/rag.yaml ; écrit reports/rag/reglage[_v2].json (RAG-3, RAG-8)
  python scripts/evaluer_rag.py tester JEU   partie « test » : mesure finale avec la configuration inscrite dans
                                             configs/rag.yaml ; écrit reports/rag/test[_v2].json (RAG-5, RAG-8) ;
                                             refuse si ce fichier existe déjà (la partie test ne sert qu'une fois)
JEU : v1 ou v2. Chaque jeu est contrôlé par son empreinte SHA-256 (inscrite au journal) : un jeu modifié est refusé.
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

# Jeu -> (fichier, empreinte inscrite au journal, suffixe des fichiers de résultats). v1 : RAG-2 ; v2 : RAG-8.
JEUX = {
    "v1": ("evaluation_rag/jeu_v1.yaml", "134f3dd5357d7dbfef10a1661cf25b5ae7527b2eb72bd8ff1fa20cd171b399da", ""),
    "v2": ("evaluation_rag/jeu_v2.yaml", "5f587dd27f1d2fd5b39d5642a7ca86e368052bed5cee8cf770cb7d2684c410db", "_v2"),
}
SORTIE = RACINE_PROJET / "reports/rag"


def _jeu(nom: str) -> dict:
    fichier, empreinte, _ = JEUX[nom]
    octets = (RACINE_BACKEND / fichier).read_bytes()
    if hashlib.sha256(octets).hexdigest() != empreinte:
        sys.exit("jeu d'évaluation modifié : empreinte différente de celle du journal (créer une nouvelle version datée)")
    return yaml.safe_load(octets.decode("utf-8"))


def _proteges() -> list[str]:
    return [e[c] for e in charger_banque_demonstrateur() for c in ("solution", "tests") if e.get(c)]


def _ecrire(nom: str, jeu: str, contenu: dict) -> None:
    SORTIE.mkdir(parents=True, exist_ok=True)
    contenu = {"date_execution_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               "jeu": f"jeu-rag-{jeu}", "empreinte_jeu": JEUX[jeu][1], **contenu}
    (SORTIE / nom).write_text(json.dumps(contenu, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"écrit : {SORTIE / nom}")


def principal(commande: str, nom_jeu: str) -> int:
    if commande not in ("regler", "tester") or nom_jeu not in JEUX:
        sys.exit(__doc__)
    config, jeu, proteges, suffixe = lire_config(), _jeu(nom_jeu), _proteges(), JEUX[nom_jeu][2]
    if commande == "regler":
        resultat = regler(config, jeu, proteges)
        for g in resultat["grille"]:
            print(f"synonymes {g['synonymes']!s:5} titre x{g['poids_titre']} seuil {g['seuil']:.2f} : succès "
                  f"{g['succes_corpus']:.3f}, abstention correcte {g['abstention_correcte']:.3f}, "
                  f"exactitude équilibrée {g['exactitude_equilibree']:.3f}")
        print(f"choisi : synonymes {resultat['synonymes_choisis']}, poids_titre {resultat['poids_titre_choisi']}, "
              f"seuil {resultat['seuil_choisi']}")
        _ecrire(f"reglage{suffixe}.json", nom_jeu, resultat)
        return 0
    sortie = SORTIE / f"test{suffixe}.json"
    if sortie.exists():
        sys.exit(f"{sortie.name} existe déjà : la partie test de ce jeu a déjà servi (une seule exécution)")
    assistant = AssistantAide(config, textes_proteges=proteges)      # lève si le seuil n'est pas fixé
    lignes = evaluer_questions(assistant, [q for q in jeu["questions"] if q["partie"] == "test"])
    recherche = config["recherche"]
    resultat = {"partie": "test", "seuil": assistant.seuil, "poids_titre": recherche.get("poids_titre", 1),
                "synonymes": bool((recherche.get("synonymes") or {}).get("actif")),
                "mesures": mesures(lignes), "questions": lignes}
    print(json.dumps(resultat["mesures"], ensure_ascii=False, indent=2))
    _ecrire(sortie.name, nom_jeu, resultat)
    return 0


if __name__ == "__main__":
    sys.exit(principal(*sys.argv[1:3]) if len(sys.argv) == 3 else __doc__)
