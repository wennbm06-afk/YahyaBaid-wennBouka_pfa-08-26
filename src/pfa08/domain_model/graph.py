"""Chargement et vérification du référentiel de compétences et du graphe de prérequis.

Contrôles (recommandation R2 de l'expertise S1) :
  1. tous les identifiants référencés par les arcs existent ;
  2. pas de boucle (arc d'un nœud vers lui-même) ni d'arc dupliqué ;
  3. acyclicité du graphe complet (tous types d'arcs confondus) ;
  4. pas de nœud isolé ;
  5. les types et statuts d'arcs appartiennent au vocabulaire autorisé ;
  6. le noyau expérimental est fermé pour les prérequis obligatoires
     (une compétence du noyau ne dépend obligatoirement que de compétences du noyau).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import networkx as nx
import yaml

TYPES_ARCS = {"obligatoire", "recommandee", "approfondissement"}
STATUTS_ARCS = {"propose", "valide", "conteste"}


@dataclass
class Referentiel:
    competences: dict[str, dict]
    arcs: list[dict]
    graphe: nx.DiGraph = field(repr=False)

    @property
    def noyau(self) -> set[str]:
        return {cid for cid, c in self.competences.items() if c.get("noyau")}


def charger_referentiel(dossier: str | Path) -> Referentiel:
    dossier = Path(dossier)
    comp = yaml.safe_load((dossier / "competences.yaml").read_text(encoding="utf-8"))
    prq = yaml.safe_load((dossier / "prerequis.yaml").read_text(encoding="utf-8"))
    competences = {c["id"]: c for c in comp["competences"]}
    arcs = prq["arcs"]
    g = nx.DiGraph()
    g.add_nodes_from(competences)
    for a in arcs:
        g.add_edge(a["source"], a["cible"], type=a["type"], statut=a["statut"])
    return Referentiel(competences, arcs, g)


def verifier_referentiel(ref: Referentiel) -> list[str]:
    """Retourne la liste des anomalies (liste vide = référentiel conforme)."""
    erreurs: list[str] = []
    ids = set(ref.competences)
    vus = set()
    for a in ref.arcs:
        s, c = a["source"], a["cible"]
        for x in (s, c):
            if x not in ids:
                erreurs.append(f"identifiant inconnu : {x} (arc {s}->{c})")
        if s == c:
            erreurs.append(f"boucle sur {s}")
        if (s, c) in vus:
            erreurs.append(f"arc dupliqué {s}->{c}")
        vus.add((s, c))
        if a["type"] not in TYPES_ARCS:
            erreurs.append(f"type d'arc invalide {a['type']} ({s}->{c})")
        if a["statut"] not in STATUTS_ARCS:
            erreurs.append(f"statut invalide {a['statut']} ({s}->{c})")
        if not str(a.get("justification", "")).strip():
            erreurs.append(f"arc sans justification {s}->{c}")
    if not nx.is_directed_acyclic_graph(ref.graphe):
        cycle = nx.find_cycle(ref.graphe)
        erreurs.append(f"cycle détecté : {cycle}")
    for n in ref.graphe.nodes:
        if ref.graphe.degree(n) == 0:
            erreurs.append(f"nœud isolé : {n}")
    for a in ref.arcs:
        if a["type"] == "obligatoire" and a["cible"] in ref.noyau and a["source"] not in ref.noyau:
            erreurs.append(f"noyau non fermé : {a['cible']} (noyau) exige {a['source']} (hors noyau)")
    return erreurs


def prerequis_bloquants(ref: Referentiel, cible: str, seulement_valides: bool = True) -> set[str]:
    """Prérequis qui bloquent l'accès à `cible` : arcs obligatoires (et validés si demandé)."""
    res = set()
    for s, _, d in ref.graphe.in_edges(cible, data=True):
        if d["type"] != "obligatoire":
            continue
        if seulement_valides and d["statut"] != "valide":
            continue
        res.add(s)
    return res


def competences_accessibles(ref: Referentiel, maitrisees: set[str], seulement_valides: bool = True) -> set[str]:
    """Compétences non maîtrisées dont tous les prérequis bloquants sont maîtrisés."""
    return {
        c for c in ref.competences
        if c not in maitrisees and prerequis_bloquants(ref, c, seulement_valides) <= maitrisees
    }


def ordre_topologique(ref: Referentiel) -> list[str]:
    return list(nx.lexicographical_topological_sort(ref.graphe))
