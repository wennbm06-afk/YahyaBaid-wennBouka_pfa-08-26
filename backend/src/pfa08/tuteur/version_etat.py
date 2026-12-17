"""Version d'un état de maîtrise : ce qui a produit chaque ligne de etat_maitrise (S8, étape B3, 17/12/2026).

Rôle : rattacher chaque mise à jour BKT enregistrée à la soumission qui l'a provoquée (requete_id), à la
configuration de suivi employée (empreinte de ses paramètres), au verdict de correction et à la version du
correcteur. Sans ces champs, un état ne pouvait être rejoué qu'en supposant que la configuration n'avait pas
changé depuis (brief S8, étape B3 : « versionner chaque état »).
Les états enregistrés avant le 17/12/2026 n'ont pas ces champs (colonnes nulles) : rien n'est reconstitué après coup.
Ce module n'importe rien de api/ ni de FastAPI.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from dataclasses import dataclass
from typing import Any

# Longueur de l'empreinte gardée (caractères hexadécimaux) : 12 suffisent à distinguer quelques configurations.
LONGUEUR_EMPREINTE = 12


@dataclass(frozen=True)
class VersionEtat:
    """Origine d'un état : soumission, configuration BKT (empreinte), verdict, version du correcteur."""

    requete_id: uuid.UUID
    config_bkt: str
    verdict: str
    version_correcteur: str


def empreinte_bkt(modele: str, parametres: dict[str, Any]) -> str:
    """Identifiant stable d'une configuration de suivi : nom du modèle et empreinte SHA-256 de ses paramètres.

    Paramètres : modele (ex. « bkt-v1-apriori »), parametres (ex. section bkt_apriori de recommandation.yaml).
    Renvoie : « <modele>:<12 premiers caractères hexadécimaux> » ; le même jeu de paramètres, dans n'importe quel
        ordre de clés, donne la même empreinte ; un seul paramètre changé en donne une autre.
    """
    canonique = json.dumps(parametres, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return f"{modele}:{hashlib.sha256(canonique.encode('ascii')).hexdigest()[:LONGUEUR_EMPREINTE]}"
