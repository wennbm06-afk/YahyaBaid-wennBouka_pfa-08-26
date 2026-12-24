/**
 * Lecture de la carte des compétences (sorti de components/CarteCompetences.tsx le 24/12/2026, MOBILE-3, règles
 * inchangées) : état d'un nœud, compétence « incomplète » (PARCOURS-1), compteur d'exercices, étiquette coupée,
 * tracé d'un arc et description lue par les lecteurs d'écran. Fonctions pures, partagées par le web et
 * l'application mobile ; testées dans lecture.test.ts.
 */
import { pourcentage } from "../format";
import * as P from "../textes/parcours";
import * as T from "../textes/progression";
import type { AvancementParcours } from "../types/api";

export type EtatCompetence = "maitrisee" | "en-cours" | "a-priori";

/** Libellés des trois états, dans l'ordre de la légende. */
export const LIBELLES_ETAT: Record<EtatCompetence, string> = T.ETATS_CARTE;

/** Non travaillée (a priori), déclarée maîtrisée par le tuteur (décision lue dans l'API, B1), ou en cours. */
export function etatCompetence(id: string, maitrise: Record<string, number>, declarees: readonly string[]): EtatCompetence {
  return !(id in maitrise) ? "a-priori" : declarees.includes(id) ? "maitrisee" : "en-cours";
}

/** Travaillée, pas finie, et ni l'exercice prochain ni l'objectif : l'apprenant l'a quittée (PARCOURS-1). */
export function estIncomplete(
  id: string,
  maitrise: Record<string, number>,
  avancement: Record<string, AvancementParcours>,
  competenceVisee: string | null,
  objectif: string | null,
): boolean {
  const a = avancement[id];
  return id in maitrise && a !== undefined && a.valides < a.total && id !== competenceVisee && id !== objectif;
}

/** « 2/5 » : exercices réussis sur le total, pour une compétence travaillée ; sinon null. */
export function compteurCompetence(id: string, maitrise: Record<string, number>, avancement: Record<string, AvancementParcours>): string | null {
  const a = avancement[id];
  return id in maitrise && a ? `${a.valides}/${a.total}` : null;
}

/** Nom coupé à `longueur` caractères (points de suspension compris). */
export function etiquetteCarte(nom: string, longueur: number): string {
  return nom.length > longueur ? `${nom.slice(0, longueur - 1).trimEnd()}…` : nom;
}

/** Courbe de Bézier horizontale : du bord droit du nœud source au bord gauche du nœud cible. */
export function cheminArc(a: { x: number; y: number }, b: { x: number; y: number }, rayon: number): string {
  const x1 = a.x + rayon, x2 = b.x - rayon, dx = (x2 - x1) / 2;
  return `M ${x1} ${a.y} C ${x1 + dx} ${a.y}, ${x2 - dx} ${b.y}, ${x2} ${b.y}`;
}

/** Ce que dit un lecteur d'écran d'un nœud de la carte. */
export function descriptionNoeud(n: {
  id: string;
  nom: string;
  valeur: number;
  etat: EtatCompetence;
  objectif: boolean;
  propose: boolean;
  visee: boolean;
  compteur: string | null;
  incomplete: boolean;
}): string {
  return `${n.id} ${n.nom} : ${pourcentage(n.valeur)}, ${LIBELLES_ETAT[n.etat]}${n.objectif ? T.ARIA_OBJECTIF : ""}${n.propose ? T.ARIA_PROPOSE : ""}${n.visee ? T.ARIA_DEFI : ""}${n.compteur ? T.ARIA_COMPTEUR.replace("{n}", n.compteur) : ""}${n.incomplete ? `, ${P.LIBELLE_INCOMPLETE}` : ""}`;
}
