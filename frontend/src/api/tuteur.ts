/**
 * Appels aux routes du tuteur : une fonction par route de l'API (backend/src/pfa08/api/routes/).
 *
 * Rôle : traduire chaque besoin de l'interface en requête HTTP typée. Les identifiants placés dans les URL
 * sont encodés (encodeURIComponent) pour qu'un caractère inattendu ne change pas la route appelée.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import type {
  EtatApprenant,
  ExercicePublic,
  NomPolitique,
  Recommandation,
  ReferentielPublic,
  ResultatInteraction,
  Sante,
  SoumissionReponse,
} from "../types/api";
import { requete } from "./client";

/** GET /sante : vérifie que le backend répond. */
export function lireSante(): Promise<Sante> {
  return requete<Sante>("/sante");
}

/** GET /competences : référentiel, seuil de maîtrise et L0. */
export function lireReferentiel(): Promise<ReferentielPublic> {
  return requete<ReferentielPublic>("/competences");
}

/** GET /exercices/{id} : énoncé et difficulté d'un exercice (jamais les tests). */
export function lireExercice(exerciceId: string): Promise<ExercicePublic> {
  return requete<ExercicePublic>(`/exercices/${encodeURIComponent(exerciceId)}`);
}

/** GET /exercices?competence=… : exercices d'une compétence, ou tous si competence est omis. */
export function listerExercices(competence?: string): Promise<ExercicePublic[]> {
  const filtre = competence ? `?competence=${encodeURIComponent(competence)}` : "";
  return requete<ExercicePublic[]>(`/exercices${filtre}`);
}

/**
 * GET /recommandations/{apprenant} : exercice suivant et justification.
 * @param politique omise : le backend applique sa politique par défaut (P2), aucune valeur fixée ici.
 */
export function lireRecommandation(apprenantId: string, politique?: NomPolitique): Promise<Recommandation> {
  const parametre = politique ? `?politique=${politique}` : "";
  return requete<Recommandation>(`/recommandations/${encodeURIComponent(apprenantId)}${parametre}`);
}

/**
 * GET /recommandations/{apprenant}/apercu : même recommandation que lireRecommandation, mais le backend ne
 * l'enregistre pas. Pour l'écran de progression : le consulter n'ajoute rien à l'historique (journal du 12/12/2026).
 */
export function lireApercuRecommandation(apprenantId: string, politique?: NomPolitique): Promise<Recommandation> {
  const parametre = politique ? `?politique=${politique}` : "";
  return requete<Recommandation>(`/recommandations/${encodeURIComponent(apprenantId)}/apercu${parametre}`);
}

/** GET /etat/{apprenant} : maîtrise des compétences déjà travaillées et historique. */
export function lireEtat(apprenantId: string): Promise<EtatApprenant> {
  return requete<EtatApprenant>(`/etat/${encodeURIComponent(apprenantId)}`);
}

/**
 * POST /interactions : soumet le code ; le backend l'exécute dans son bac à sable puis met à jour la maîtrise.
 * La clé requete_id doit être générée UNE fois par soumission et réutilisée si l'envoi est retenté.
 */
export function soumettreReponse(soumission: SoumissionReponse): Promise<ResultatInteraction> {
  return requete<ResultatInteraction>("/interactions", { methode: "POST", corps: soumission });
}
