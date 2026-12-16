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
