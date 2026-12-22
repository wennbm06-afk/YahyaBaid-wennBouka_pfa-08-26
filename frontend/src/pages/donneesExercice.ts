/**
 * Données de l'écran d'exercice : chargement (recommandation, exercice, référentiel, état) et lecture du résultat
 * d'une soumission. Séparé de Exercice.tsx (COURS-1, 22/12/2026), qui dépassait 300 lignes ; logique inchangée.
 */
import { emettreRecommandation, lireApercuRecommandation, lireCorrectionsVues, lireEtat, lireExercice, lireReferentiel } from "../api/tuteur";
import type { EtatApprenant, EtatMaitrise, ExercicePublic, Recommandation, ReferentielPublic, ResultatInteraction } from "../types/api";

/** Vrai si la réponse a été jugée (verdict pédagogique) : correction et mise à jour BKT sont alors présentes. */
export function estJugee(r: ResultatInteraction): r is ResultatInteraction & { maitrise: EtatMaitrise; correct: boolean } {
  return r.maitrise !== null && r.correct !== null;
}

/**
 * Données nécessaires à l'écran : recommandation, exercice affiché (s'il y en a un), référentiel, et état de
 * l'apprenant (maîtrises exactes, pour afficher la justification sans double arrondi, comme la progression).
 */
export interface DonneesExercice {
  recommandation: Recommandation;
  exercice: ExercicePublic | null;
  referentiel: ReferentielPublic;
  etat: EtatApprenant;
  /** Exercices dont l'apprenant a vu la correction : ils ne sont plus comptés (CORR-1). */
  correctionsVues: string[];
}

/**
 * Charge la recommandation puis l'exercice à afficher ; référentiel et état sont chargés en parallèle.
 * Exercice imposé (détour par un prérequis, ou exercice similaire après une correction, CORR-1) : la
 * recommandation est lue sans être enregistrée, et l'exercice affiché est celui imposé.
 */
export async function chargerExercice(
  apprenantId: string,
  objectif: string | null,
  exerciceImpose: string | null,
  emissionId: string,
): Promise<DonneesExercice> {
  const [recommandation, referentiel, etat, correctionsVues] = await Promise.all([
    exerciceImpose
      ? lireApercuRecommandation(apprenantId, objectif)
      : emettreRecommandation({ apprenant_id: apprenantId, objectif, emission_id: emissionId }),
    lireReferentiel(),
    lireEtat(apprenantId),
    lireCorrectionsVues(apprenantId),
  ]);
  const exerciceId = exerciceImpose ?? recommandation.exercice_id;
  const exercice = exerciceId ? await lireExercice(exerciceId) : null;
  return { recommandation, exercice, referentiel, etat, correctionsVues };
}
