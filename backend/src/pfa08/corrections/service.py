"""Règles des corrections (CORR-1, 22/12/2026, demande du binôme).

« La correction doit être proposée, mais l'exercice ne doit pas être noté comme réussi : l'apprenant doit recevoir
un autre exercice similaire pour valider. » Donc :
  * voir la correction d'un exercice la note pour l'apprenant (dépôt) ; elle est toujours proposée ;
  * un exercice dont la correction a été vue n'est plus compté pour cet apprenant : POST /interactions le refuse
    (409) ; POST /essais le corrige sans rien enregistrer (aucune estimation BKT modifiée) ;
  * l'exercice similaire est d'abord une VARIANTE du même exercice (VAR-1 : même question, autres noms et autres
    valeurs ; tuteur/variantes.py) dont la correction n'a pas été vue, dans l'ordre V1, V2, V3 ; une fois les trois
    vues, un autre exercice de la même compétence, de difficulté la plus proche (puis par identifiant). Aucun : None.
La recommandation (configs/recommandation.yaml, politiques) n'est pas modifiée.
"""
from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timezone
from typing import Any

from pfa08.corrections.depot import DepotCorrections


class ServiceCorrections:
    def __init__(self, depot: DepotCorrections, exercices: dict[str, dict[str, Any]],
                 horloge: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
                 variantes: dict[str, dict[str, Any]] | None = None):
        self.depot, self.exercices, self.horloge = depot, exercices, horloge
        self.variantes = variantes or {}

    def _trouver(self, exercice_id: str) -> dict[str, Any]:
        """Exercice de la banque ou variante ; KeyError si inconnu."""
        return self.exercices[exercice_id] if exercice_id in self.exercices else self.variantes[exercice_id]

    def est_vue(self, apprenant: str, exercice_id: str) -> bool:
        return exercice_id in self.depot.vues(apprenant)

    def montrer(self, apprenant: str, exercice_id: str) -> tuple[dict[str, Any], str | None]:
        """Note la correction comme vue ; renvoie l'exercice (avec sa solution) et l'identifiant de l'exercice
        similaire à proposer (ou None). Lève KeyError si l'exercice est inconnu."""
        exercice = self._trouver(exercice_id)
        self.depot.noter(apprenant, exercice_id, self.horloge())
        return exercice, self.similaire(apprenant, exercice_id)

    def similaire(self, apprenant: str, exercice_id: str) -> str | None:
        reference = self._trouver(exercice_id)
        vues = self.depot.vues(apprenant)
        origine = reference.get("origine", reference["id"])
        for v in self.variantes.values():                 # ordre du fichier : V1, V2, V3
            if v["origine"] == origine and v["id"] != exercice_id and v["id"] not in vues:
                return v["id"]
        reference = self.exercices[origine]
        candidats = [e for e in self.exercices.values()
                     if e["competence"] == reference["competence"] and e["id"] != origine and e["id"] not in vues]
        if not candidats:
            return None
        return min(candidats, key=lambda e: (abs(float(e["difficulte"]) - float(reference["difficulte"])), e["id"]))["id"]
