/**
 * Appels aux routes du tuteur : une fonction par route de l'API (backend/src/pfa08/api/routes/).
 *
 * Rôle : traduire chaque besoin de l'interface en requête HTTP typée. Les identifiants placés dans les URL
 * sont encodés (encodeURIComponent) pour qu'un caractère inattendu ne change pas la route appelée.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import type {
  CorrectionPublique,
  CoursPublic,
  DemandeAide,
  DemandeRecommandation,
  EtatApprenant,
  ExercicePublic,
  NomPolitique,
  Recommandation,
  ReferentielPublic,
  ReponseAide,
  ResultatEssai,
  ResultatInteraction,
  Sante,
  SoumissionReponse,
} from "../types/api";
import type { HistoriqueApprenant } from "../types/historique";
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

/** Chaîne de requête des recommandations : seuls les paramètres donnés sont envoyés. */
function parametresRecommandation(objectif?: string | null, politique?: NomPolitique): string {
  const parametres = new URLSearchParams();
  if (objectif) parametres.set("objectif", objectif);
  if (politique) parametres.set("politique", politique);
  const texte = parametres.toString();
  return texte ? `?${texte}` : "";
}

/**
 * POST /recommandations : exercice suivant et justification, enregistrés UNE fois par emission_id (B3, 17/12/2026).
 * Générer emission_id une fois par recommandation voulue et le réutiliser si l'appel est refait (double rendu de
 * React en développement, nouvelle tentative) : le backend rend alors la même réponse sans l'enregistrer à nouveau.
 */
export function emettreRecommandation(demande: DemandeRecommandation): Promise<Recommandation> {
  return requete<Recommandation>("/recommandations", { methode: "POST", corps: demande });
}

/**
 * GET /recommandations/{apprenant} : DÉPRÉCIÉE côté backend (B3), plus utilisée par l'interface ; gardée pour mémoire.
 * Exercice suivant et justification, enregistrés à CHAQUE appel.
 * @param objectif compétence choisie par l'apprenant ; omise ou null : le tuteur choisit (journal du 13/12/2026).
 * @param politique omise : le backend applique sa politique par défaut (P2), aucune valeur fixée ici.
 */
export function lireRecommandation(apprenantId: string, objectif?: string | null, politique?: NomPolitique): Promise<Recommandation> {
  return requete<Recommandation>(`/recommandations/${encodeURIComponent(apprenantId)}${parametresRecommandation(objectif, politique)}`);
}

/**
 * GET /recommandations/{apprenant}/apercu : même recommandation que lireRecommandation, mais le backend ne
 * l'enregistre pas. Pour l'écran de progression : le consulter n'ajoute rien à l'historique (journal du 12/12/2026).
 */
export function lireApercuRecommandation(apprenantId: string, objectif?: string | null, politique?: NomPolitique): Promise<Recommandation> {
  return requete<Recommandation>(
    `/recommandations/${encodeURIComponent(apprenantId)}/apercu${parametresRecommandation(objectif, politique)}`,
  );
}

/** GET /historique/{apprenant} : dernières réponses comptées, avec le code envoyé (HISTO-1, 23/12/2026). */
export function lireHistorique(apprenantId: string): Promise<HistoriqueApprenant> {
  return requete<HistoriqueApprenant>(`/historique/${encodeURIComponent(apprenantId)}`);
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

/**
 * POST /aide : extraits cités du tutoriel officiel de Python, ou abstention (RAG-7, 20/12/2026).
 * Ne modifie ni l'estimation BKT ni l'historique ; n'exécute aucun code.
 */
export function demanderAide(demande: DemandeAide): Promise<ReponseAide> {
  return requete<ReponseAide>("/aide", { methode: "POST", corps: demande });
}

/** GET /cours/{competence} : mini-cours tiré du tutoriel, montré avant l'exercice (COURS-1, 22/12/2026). */
export function lireCours(competence: string): Promise<CoursPublic> {
  return requete<CoursPublic>(`/cours/${encodeURIComponent(competence)}`);
}

/** POST /corrections : montre la correction ; l'exercice n'est ensuite plus compté (CORR-1, 22/12/2026). */
export function voirCorrection(apprenantId: string, exerciceId: string): Promise<CorrectionPublique> {
  return requete<CorrectionPublique>("/corrections", { methode: "POST", corps: { apprenant_id: apprenantId, exercice_id: exerciceId } });
}

/** GET /corrections/{apprenant} : exercices dont l'apprenant a déjà vu la correction. */
export function lireCorrectionsVues(apprenantId: string): Promise<string[]> {
  return requete<string[]>(`/corrections/${encodeURIComponent(apprenantId)}`);
}

/** POST /essais : corrige le code sans l'enregistrer (exercice dont la correction a été vue). */
export function essayerCode(apprenantId: string, exerciceId: string, code: string): Promise<ResultatEssai> {
  return requete<ResultatEssai>("/essais", { methode: "POST", corps: { apprenant_id: apprenantId, exercice_id: exerciceId, code } });
}
