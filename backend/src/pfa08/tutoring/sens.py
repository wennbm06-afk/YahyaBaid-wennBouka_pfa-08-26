"""Recherche par le sens : plongements d'un petit modèle local (RAG-9, 22/12/2026).

Un modèle d'encodage multilingue (configs/rag.yaml, section recherche.sens : nom et version figés) transforme la
question et chaque paragraphe du corpus en vecteurs ; la similarité cosinus mesure leur proximité de sens, même
quand ils n'ont aucun mot en commun (« créer une variable » / « affecter une valeur à une variable »).

* Le modèle est téléchargé une fois (Hugging Face, version figée par son empreinte de commit) puis lu en local ;
  aucune question n'est envoyée au dehors : tout le calcul se fait sur le poste.
* Similarité d'un passage = maximum sur ses paragraphes (un passage long n'est pas dilué), chaque paragraphe étant
  précédé du titre du passage. Les vecteurs du corpus sont calculés une fois et gardés dans un cache local
  (dossier non versionné), identifié par le modèle, sa version et l'empreinte du texte du corpus.
* Pas de dépendance à la recherche par mots : recherche.py combine les deux scores.
"""
from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path

from pfa08.tutoring.corpus import Corpus

RACINE_BACKEND = Path(__file__).resolve().parents[3]


class ModeleSensIndisponible(Exception):
    """Le modèle d'encodage n'a pas pu être chargé (non téléchargé, bibliothèque absente...)."""


def paragraphes(texte: str) -> list[str]:
    """Paragraphes non vides d'un passage (séparés par une ligne vide)."""
    return [b.strip() for b in texte.split("\n\n") if b.strip()]


class EncodeurSens:
    """Encodeur de phrases : moyenne des états cachés du modèle sur les jetons, puis normalisation (méthode E5)."""

    def __init__(self, config_sens: dict):
        try:
            import torch
            from transformers import AutoModel, AutoTokenizer
        except ImportError as e:  # bibliothèque absente : la recherche par le sens est indisponible
            raise ModeleSensIndisponible(str(e)) from e
        self.torch = torch
        self.config = config_sens
        options = {"revision": config_sens["revision"], "local_files_only": config_sens.get("hors_ligne", True)}
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(config_sens["modele"], **options)
            self.modele = AutoModel.from_pretrained(config_sens["modele"], use_safetensors=True, **options)
        except OSError as e:
            raise ModeleSensIndisponible(str(e)) from e
        self.modele.eval()

    def encoder(self, textes: list[str], prefixe: str):
        """Matrice (n, d) de vecteurs normalisés ; `prefixe` : « query: » ou « passage: » (convention E5)."""
        torch = self.torch
        vecteurs = []
        lot = self.config["lot"]
        with torch.inference_mode():
            for debut in range(0, len(textes), lot):
                entrees = self.tokenizer([prefixe + t for t in textes[debut:debut + lot]], padding=True,
                                         truncation=True, max_length=self.config["longueur_max_jetons"],
                                         return_tensors="pt")
                etats = self.modele(**entrees).last_hidden_state
                masque = entrees["attention_mask"].unsqueeze(-1).to(etats.dtype)
                moyenne = (etats * masque).sum(1) / masque.sum(1).clamp(min=1e-9)
                vecteurs.append(torch.nn.functional.normalize(moyenne, dim=-1))
        return torch.cat(vecteurs) if vecteurs else torch.zeros((0, self.modele.config.hidden_size))


class IndexSens:
    """Vecteurs des paragraphes du corpus et similarité question-passage."""

    def __init__(self, corpus: Corpus, config_sens: dict, encodeur: EncodeurSens | None = None):
        self.config = config_sens
        self.encodeur = encodeur or EncodeurSens(config_sens)
        torch = self.encodeur.torch
        textes, appartenance = [], []
        for i, p in enumerate(corpus.passages):
            for b in paragraphes(p.texte) or [p.titre]:
                textes.append(f"{p.titre}\n{b}")
                appartenance.append(i)
        self.appartenance = torch.tensor(appartenance)
        self.n = len(corpus.passages)
        self.vecteurs = self._vecteurs_en_cache(textes)
        # Mémoire des dernières questions : le réglage pose la même question pour chaque point de la grille.
        self.similarites = lru_cache(maxsize=self.config.get("memoire_questions", 256))(self._similarites)

    def _vecteurs_en_cache(self, textes: list[str]):
        torch = self.encodeur.torch
        empreinte = hashlib.sha256("\x00".join(textes).encode("utf-8")).hexdigest()[:16]
        nom = f"{self.config['modele'].replace('/', '_')}-{self.config['revision'][:12]}-{empreinte}.pt"
        fichier = RACINE_BACKEND / self.config["cache"] / nom
        if fichier.exists():
            return torch.load(fichier)
        vecteurs = self.encodeur.encoder(textes, self.config["prefixe_passage"])
        fichier.parent.mkdir(parents=True, exist_ok=True)
        torch.save(vecteurs, fichier)
        return vecteurs

    def _similarites(self, question: str) -> list[float]:
        """Similarité cosinus de la question avec chaque passage (maximum sur ses paragraphes), dans l'ordre du corpus."""
        torch = self.encodeur.torch
        q = self.encodeur.encoder([question], self.config["prefixe_question"])[0]
        par_paragraphe = self.vecteurs @ q
        par_passage = torch.full((self.n,), -1.0).scatter_reduce(0, self.appartenance, par_paragraphe, reduce="amax")
        return par_passage.tolist()
