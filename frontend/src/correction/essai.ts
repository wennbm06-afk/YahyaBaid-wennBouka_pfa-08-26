/**
 * Message d'un essai non compté après la correction (CORR-1, 22/12/2026 ; sorti de components/PanneauCorrection.tsx
 * le 24/12/2026, MOBILE-2, sans changement) : fonction pure, partagée par le web et l'application mobile.
 */
import { ESSAI_FAUX, ESSAI_INCIDENT, ESSAI_JUSTE, ESSAI_TEMPS } from "../textes/correction";
import type { ResultatEssai } from "../types/api";

/** Phrase à montrer pour le résultat d'un essai (juste, trop long, incident, ou faux). */
export function messageEssai(r: ResultatEssai): string {
  if (r.correct) return ESSAI_JUSTE;
  if (r.verdict === "temps_depasse") return ESSAI_TEMPS;
  if (r.correct === null) return ESSAI_INCIDENT;
  return ESSAI_FAUX;
}
