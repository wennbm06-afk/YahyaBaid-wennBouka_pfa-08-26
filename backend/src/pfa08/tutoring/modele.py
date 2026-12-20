"""Client du modèle de langage local (RAG, temps 2 ; étape RAG-6) : API HTTP d'Ollama, machine locale seulement.

Rôle : envoyer une consigne et un texte à un modèle servi par Ollama (POST /api/generate, sans flux) et renvoyer le
texte produit. Rien d'autre : ni recherche, ni garde-fou, ni choix de ce qui est envoyé (voir redaction.py).
Règle de l'expertise S7 (Q4) : modèle local de préférence ; un service externe seulement après approbation de
l'école. Le client refuse donc toute adresse qui n'est pas la machine elle-même (localhost, 127.0.0.1, ::1).
Seules la bibliothèque standard (urllib) et la configuration (section modele de configs/rag.yaml) sont utilisées.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from urllib.parse import urlparse

HOTES_LOCAUX = frozenset({"localhost", "127.0.0.1", "::1"})


class ModeleIndisponible(RuntimeError):
    """Le modèle n'a pas répondu (serveur arrêté, délai dépassé, réponse illisible ou vide)."""


class AdresseNonLocale(ValueError):
    """L'adresse configurée n'est pas la machine locale : refusée sans approbation de l'école (S7, Q4)."""


class ClientOllama:
    """Appelle un modèle Ollama local ; `config` est la section modele de configs/rag.yaml."""

    def __init__(self, config: dict):
        hote = urlparse(config["url"]).hostname
        if hote not in HOTES_LOCAUX:
            raise AdresseNonLocale(f"adresse du modèle non locale : {hote!r}")
        if not config.get("nom"):
            raise ValueError("modele.nom non fixé (configs/rag.yaml)")
        self.url = config["url"].rstrip("/") + "/api/generate"
        self.nom = config["nom"]
        self.delai_s = config["delai_s"]
        self.options = dict(config.get("options") or {})

    def generer(self, consigne: str, texte: str, jetons_max: int) -> str:
        """Texte produit par le modèle pour cette consigne (system) et ce texte (prompt).

        Lève : ModeleIndisponible si le serveur ne répond pas dans le délai ou renvoie une réponse vide.
        """
        corps = json.dumps({"model": self.nom, "system": consigne, "prompt": texte, "stream": False,
                            "options": {**self.options, "num_predict": jetons_max}}).encode("utf-8")
        requete = urllib.request.Request(self.url, data=corps, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(requete, timeout=self.delai_s) as r:
                reponse = json.loads(r.read().decode("utf-8")).get("response", "")
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            raise ModeleIndisponible(f"modèle indisponible : {type(e).__name__}") from None
        if not reponse.strip():
            raise ModeleIndisponible("réponse vide du modèle")
        return reponse.strip()
