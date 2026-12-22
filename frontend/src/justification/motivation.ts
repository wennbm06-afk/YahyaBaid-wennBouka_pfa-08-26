/**
 * « Pourquoi cet exercice ? » en mots (MOTIV-1, 22/12/2026) : calcul pur, sans rendu.
 *
 * Traduit la justification du tuteur (recommendation/politiques.py) en une accroche et quelques phrases, sans
 * chiffre : connaissance estimée de la compétence (découverte, en cours, presque acquise), prérequis déjà solides
 * ou encore fragiles, difficulté par rapport à la difficulté visée, diversité (changement d'angle après des
 * échecs), objectif choisi, tirage au hasard (P0), compétence à finir (PARCOURS-1, 22/12/2026). Chaque phrase
 * correspond à un champ réellement présent.
 * Seuils : SEUILS_MOTIVATION de config.ts ; textes : textes/motivation.ts.
 */
import { SEUILS_MOTIVATION } from "../config";
import * as T from "../textes/motivation";
import type { Recommandation } from "../types/api";

export interface Motivation {
  accroche: string | null;
  phrases: string[];
}

function remplir(modele: string, valeurs: Record<string, string>): string {
  return modele.replace(/\{(\w)\}/g, (_, cle: string) => valeurs[cle] ?? "");
}

/** Liste lisible : « A », « A et B », « A, B et C ». */
export function enumerer(noms: string[]): string {
  if (noms.length <= 1) return noms.join("");
  return `${noms.slice(0, -1).join(", ")} et ${noms[noms.length - 1]}`;
}

export function motivation(
  recommandation: Recommandation,
  nomCompetence: (id: string) => string,
  maitrises: Record<string, number> = {},
): Motivation {
  const j = recommandation.justification;
  const phrases: string[] = [];
  let accroche: string | null = null;
  const lire = (id: string, arrondie: number) => maitrises[id] ?? arrondie;

  if (j.competence && j.maitrise !== undefined) {
    const m = lire(j.competence, j.maitrise);
    const c = nomCompetence(j.competence);
    if (m < SEUILS_MOTIVATION.decouverte) {
      accroche = remplir(T.ACCROCHE_DECOUVERTE, { c });
      phrases.push(T.PHRASE_DECOUVERTE);
    } else if (m < SEUILS_MOTIVATION.presque) {
      accroche = remplir(T.ACCROCHE_PROGRES, { c });
      phrases.push(T.PHRASE_PROGRES);
    } else {
      accroche = remplir(T.ACCROCHE_PRESQUE, { c });
      phrases.push(T.PHRASE_PRESQUE);
    }
  }
  if (j.parcours) {
    const reste = j.parcours.total - j.parcours.valides;
    const r = T.RESTANTS[reste] ?? `encore ${reste} exercices`;
    phrases.unshift(remplir(T.PHRASE_PARCOURS, { c: nomCompetence(j.parcours.competence), r }));
  }
  const prerequis = j.prerequis ?? [];
  const solides = prerequis.filter((p) => lire(p.source, p.maitrise) >= SEUILS_MOTIVATION.presque).map((p) => nomCompetence(p.source));
  const fragiles = prerequis.filter((p) => lire(p.source, p.maitrise) < SEUILS_MOTIVATION.presque).map((p) => nomCompetence(p.source));
  if (solides.length > 0) phrases.push(remplir(T.PHRASE_BASES, { p: enumerer(solides) }));
  if (fragiles.length > 0) phrases.push(remplir(T.PHRASE_BASES_FRAGILES, { p: enumerer(fragiles) }));
  if (j.difficulte !== undefined && j.difficulte_cible !== undefined) {
    phrases.push(j.difficulte < j.difficulte_cible ? T.PHRASE_PLUS_FACILE : T.PHRASE_NIVEAU);
  }
  if (j.diversite !== undefined && j.diversite < 1) phrases.push(T.PHRASE_VARIER);
  if (recommandation.objectif) phrases.push(remplir(T.PHRASE_OBJECTIF, { o: nomCompetence(recommandation.objectif) }));
  if (j.nb_candidats !== undefined) phrases.push(T.PHRASE_HASARD);
  return { accroche, phrases };
}
