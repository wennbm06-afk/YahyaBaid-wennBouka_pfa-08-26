/**
 * Disposition de la carte des compétences : place chaque compétence du noyau dans une colonne selon sa
 * profondeur dans le graphe de prérequis, puis ordonne chaque colonne pour limiter les croisements d'arcs.
 *
 * Module pur (aucun rendu) : il ne dépend que des données de GET /competences, rien n'est codé en dur.
 * Jalon : refonte de l'interface « carnet de progression » (journal du 12/12/2026).
 */
import type { CompetencePublique, TypeArc } from "../types/api";

/** Position d'une compétence dans le dessin. */
export interface NoeudPlace {
  id: string;
  colonne: number;
  x: number;
  y: number;
}

/** Arc de prérequis entre deux compétences dessinées (source -> cible). */
export interface ArcPlace {
  source: string;
  cible: string;
  type: TypeArc;
}

/** Résultat de la disposition : nœuds placés, arcs, taille totale du dessin. */
export interface Disposition {
  noeuds: Map<string, NoeudPlace>;
  arcs: ArcPlace[];
  largeur: number;
  hauteur: number;
}

/** Écarts et marge du dessin (voir GEOMETRIE_CARTE dans config.ts). */
export interface Geometrie {
  pasX: number;
  pasY: number;
  marge: number;
}

/**
 * Profondeur de chaque compétence = longueur du plus long chemin de prérequis qui y mène.
 * Pourquoi le plus long chemin (et non le niveau du référentiel) : chaque arc va alors strictement vers la
 * droite, ce qui rend le sens « prérequis -> compétence » lisible. Seuls les arcs internes à l'ensemble comptent.
 */
function profondeurs(competences: CompetencePublique[]): Map<string, number> {
  const parId = new Map(competences.map((c) => [c.id, c]));
  const memo = new Map<string, number>();
  const enCours = new Set<string>(); // garde-fou : le graphe est acyclique (contrôlé en S2), on ne boucle pas s'il ne l'était plus

  const calculer = (id: string): number => {
    const connue = memo.get(id);
    if (connue !== undefined) return connue;
    if (enCours.has(id)) return 0;
    enCours.add(id);
    const sources = (parId.get(id)?.prerequis ?? []).filter((p) => parId.has(p.source));
    const profondeur = sources.length === 0 ? 0 : 1 + Math.max(...sources.map((p) => calculer(p.source)));
    enCours.delete(id);
    memo.set(id, profondeur);
    return profondeur;
  };

  competences.forEach((c) => calculer(c.id));
  return memo;
}

/**
 * Place les compétences données (en pratique : le noyau).
 * Ordre dans une colonne : moyenne des rangs de leurs prérequis déjà placés (heuristique du barycentre),
 * puis identifiant ; une passe suffit pour un graphe de cette taille.
 */
export function disposer(competences: CompetencePublique[], geometrie: Geometrie): Disposition {
  const profondeur = profondeurs(competences);
  const nbColonnes = Math.max(0, ...profondeur.values()) + 1;
  const colonnes: CompetencePublique[][] = Array.from({ length: nbColonnes }, () => []);
  competences.forEach((c) => colonnes[profondeur.get(c.id) ?? 0].push(c));

  const rang = new Map<string, number>();
  colonnes.forEach((colonne) => {
    const barycentre = (c: CompetencePublique): number => {
      const rangs = c.prerequis.map((p) => rang.get(p.source)).filter((r): r is number => r !== undefined);
      return rangs.length ? rangs.reduce((a, b) => a + b, 0) / rangs.length : 0;
    };
    colonne.sort((a, b) => barycentre(a) - barycentre(b) || a.id.localeCompare(b.id));
    colonne.forEach((c, i) => rang.set(c.id, i));
  });

  const nbLignes = Math.max(1, ...colonnes.map((c) => c.length));
  const noeuds = new Map<string, NoeudPlace>();
  colonnes.forEach((colonne, k) => {
    const decalage = (nbLignes - colonne.length) / 2; // colonne centrée verticalement
    colonne.forEach((c, i) => {
      noeuds.set(c.id, {
        id: c.id,
        colonne: k,
        x: geometrie.marge + k * geometrie.pasX,
        y: geometrie.marge + (i + decalage) * geometrie.pasY,
      });
    });
  });

  const arcs: ArcPlace[] = competences.flatMap((c) =>
    c.prerequis.filter((p) => noeuds.has(p.source)).map((p) => ({ source: p.source, cible: c.id, type: p.type })),
  );

  return {
    noeuds,
    arcs,
    largeur: 2 * geometrie.marge + (nbColonnes - 1) * geometrie.pasX,
    hauteur: 2 * geometrie.marge + (nbLignes - 1) * geometrie.pasY,
  };
}
