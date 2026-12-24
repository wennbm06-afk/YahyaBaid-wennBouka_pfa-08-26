/**
 * Types de GET /historique (HISTO-1, 23/12/2026) : miroir de backend/src/pfa08/api/routes/historique.py et de
 * tuteur/historique.py. À part de types/api.ts pour garder ce fichier sous 300 lignes.
 */
import type { StatutExecution } from "./api";

/**
 * Verdict d'une réponse de l'historique : celui de l'exécution pour une réponse comptée ; pour une réponse non comptée
 * (HISTO-2, 23/12/2026), « incident_technique » ou « erreur_correcteur ».
 */
export type StatutReponse = StatutExecution;

/** Une réponse comptée de GET /historique (HISTO-1, 23/12/2026) : jamais les tests ni la solution. */
export interface ReponseHistorique {
  exercice_id: string;
  /** Exercice de la banque dont dérive une variante (lui-même sinon). */
  origine: string;
  competence: string | null;
  enonce: string | null;
  /** Date ISO 8601. */
  horodatage: string;
  correct: boolean;
  statut_execution: StatutReponse;
  /** Code envoyé par l'apprenant. */
  code: string;
  correction_vue: boolean;
  /** Faux pour une réponse arrêtée par un incident : elle n'a pas changé l'estimation (HISTO-2). */
  comptee: boolean;
}

/** Réponse de GET /historique/{apprenant_id} : la plus récente d'abord, au plus reponses_max. */
export interface HistoriqueApprenant {
  apprenant_id: string;
  reponses_max: number;
  reponses: ReponseHistorique[];
}
