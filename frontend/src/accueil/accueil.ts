/**
 * Règles d'affichage de l'accueil de l'apprenant (ACCUEIL-2, 23/12/2026) : salutation selon l'heure, conseil du jour.
 * Fonctions pures (heure et date passées en argument) : testées dans accueil.test.ts.
 */
import { CONSEILS, HEURES_JOUR, SALUT_JOUR, SALUT_SOIR } from "../textes/accueil";

/** « Bonjour, X » entre HEURES_JOUR.debut et HEURES_JOUR.fin (heure locale), « Bonsoir, X » sinon. */
export function salutation(pseudonyme: string, heure: number): string {
  const jour = heure >= HEURES_JOUR.debut && heure < HEURES_JOUR.fin;
  return (jour ? SALUT_JOUR : SALUT_SOIR).replace("{p}", pseudonyme);
}

/** Rang du jour dans l'année (1er janvier = 0). */
function rangDuJour(date: Date): number {
  return Math.floor((Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) - Date.UTC(date.getFullYear(), 0, 1)) / 86400000);
}

/** Conseil du jour : le même toute la journée, un autre le lendemain. */
export function conseilDuJour(date: Date, conseils: readonly string[] = CONSEILS): string {
  return conseils[rangDuJour(date) % conseils.length];
}
