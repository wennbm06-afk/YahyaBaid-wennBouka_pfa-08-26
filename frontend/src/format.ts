/**
 * Mise en forme des nombres et libellés affichés à l'apprenant (en français).
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import type { StatutExecution, TypeArc } from "./types/api";

/** Probabilité (0 à 1) en pourcentage arrondi à l'unité, virgule française : 0.953 -> « 95 % ». */
export function pourcentage(p: number): string {
  return `${Math.round(p * 100)} %`;
}

/** Nombre décimal à deux chiffres, virgule française : 0.16 -> « 0,16 ». */
export function decimal(x: number): string {
  return x.toLocaleString("fr-FR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

/** Libellé lisible du statut d'exécution renvoyé par le bac à sable. */
export const LIBELLES_STATUT: Record<StatutExecution, string> = {
  ok: "Tous les tests passent",
  echec_test: "Au moins un test échoue",
  erreur: "Le code produit une erreur",
  timeout: "Temps d'exécution dépassé",
  erreur_correcteur: "Le correcteur de cet exercice est en défaut",
  incident_technique: "Incident technique pendant la correction",
};

/** Libellé lisible du type d'arc de prérequis. */
export const LIBELLES_ARC: Record<TypeArc, string> = {
  obligatoire: "obligatoire",
  recommandee: "recommandé",
  approfondissement: "approfondissement",
};

/** Date ISO 8601 en toutes lettres, à la française : "2026-12-22T10:00:00Z" -> « 22 décembre 2026 » (UI-3, 22/12/2026). */
export function dateLongue(iso: string): string {
  return new Date(iso).toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" });
}

/**
 * Ancienneté lisible d'un horodatage ISO (sessions, SESSIONS-1) : « à l'instant », « il y a 5 min », « il y a 3 h »,
 * puis la date et l'heure au-delà d'un jour. `maintenant` en millisecondes (Date.now() par défaut, fixé dans les tests).
 */
export function ilYa(iso: string, maintenant: number = Date.now()): string {
  const minutes = Math.floor((maintenant - new Date(iso).getTime()) / 60000);
  if (minutes < 1) return "à l'instant";
  if (minutes < 60) return `il y a ${minutes} min`;
  if (minutes < 24 * 60) return `il y a ${Math.floor(minutes / 60)} h`;
  return dateHeure(iso);
}

/** Date et heure courtes d'un horodatage ISO : « 23 déc. 2026, 14:05 » (historique, HISTO-1). */
export function dateHeure(iso: string): string {
  return new Date(iso).toLocaleString("fr-FR", { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });
}
