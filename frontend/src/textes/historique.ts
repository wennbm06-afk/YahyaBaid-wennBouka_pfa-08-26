/**
 * Textes de l'historique des réponses, page Profil (HISTO-1, 23/12/2026, demande du binôme : « revoir mes réponses,
 * mes fautes »). Les réponses viennent de GET /historique : le code envoyé et son verdict, jamais la solution.
 */
import type { StatutReponse } from "../types/historique";

export const TITRE_HISTORIQUE = "Historique de vos réponses";
export const INTRO_HISTORIQUE =
  "Chaque réponse envoyée, de la plus récente à la plus ancienne. Ouvrez-en une pour relire votre code et l'énoncé.";
export const FILTRE_TOUT = "Toutes";
export const FILTRE_ERREURS = "À revoir";
export const AUCUNE_REPONSE = "Vous n'avez encore envoyé aucune réponse : elles apparaîtront ici.";
export const AUCUNE_ERREUR = "Aucune réponse à revoir : toutes vos réponses ont passé les tests. Bravo !";
export const CHARGEMENT_HISTORIQUE = "Lecture de vos réponses…";
export const TITRE_ENONCE = "Énoncé";
export const TITRE_CODE = "Votre code";
export const MARQUE_CORRECTION_VUE = "correction vue";
/** {o} : exercice d'origine d'une variante. */
export const MARQUE_VARIANTE = "exercice similaire à {o}";
export const NOTE_NON_COMPTES = "Les essais faits dans le panneau de correction ne sont pas comptés : ils n'apparaissent pas ici.";
/** {n} : nombre de réponses montrées. */
export const NOTE_LIMITE = "Seules vos {n} dernières réponses sont montrées.";
/** {n}, {t} : réponses justes et total montré. */
export const RESUME_HISTORIQUE = "{n} réussie(s) sur {t}";

export const LIBELLES_VERDICT: Record<StatutReponse, string> = {
  ok: "Réussie",
  echec_test: "Tests non passés",
  erreur: "Erreur à l'exécution",
  timeout: "Temps dépassé",
};
