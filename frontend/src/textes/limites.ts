/**
 * Textes de l'encart « Limites de ce démonstrateur », affiché sur tous les écrans (étape B1 de S8, 16/12/2026).
 *
 * Pourquoi : l'expertise S6 (Q2) demande d'afficher les limites ; aucune configuration du suivi n'est validée
 * pédagogiquement. Le texte ne contient aucun chiffre : le seuil et les valeurs viennent de l'API, là où ils
 * sont affichés. Formulations prudentes du projet : « estimation BKT » (et non « maîtrise ») pour la
 * probabilité, « isolation par processus » pour la correction.
 */

/** Titre de l'encart (toujours visible). */
export const TITRE_LIMITES = "Limites de ce démonstrateur";

/** Phrase courte, toujours visible sous le titre. */
export const RESUME_LIMITES =
  "Prototype expérimental : les pourcentages sont des estimations d'un modèle, pas une mesure de vos connaissances.";

/** Points détaillés, visibles en dépliant l'encart. */
export const POINTS_LIMITES: readonly string[] = [
  "La connaissance estimée vient d'un modèle de suivi (BKT) dont les paramètres sont fixés a priori : ils n'ont pas été ajustés sur des élèves.",
  "« Déclarée maîtrisée » est une décision du tuteur : l'estimation a franchi un seuil. Lors des simulations du projet, cette règle a souvent conclu trop tôt ; elle n'est pas validée pédagogiquement.",
  "La probabilité de réussite prévue est calculée avant votre réponse ; elle ne juge pas votre code.",
  "Les exercices n'ont pas encore été relus par l'encadrant ; une consigne de méthode (« avec une boucle while »…) n'est pas toujours vérifiée par les tests.",
  "Votre code est exécuté sur le serveur avec isolation par processus et limites de temps et de mémoire : ce n'est pas un bac à sable renforcé.",
  "L'aide cite des extraits du tutoriel officiel de Python choisis par une recherche de mots : un extrait cité peut ne pas répondre à la question, et quelques sections du tutoriel sont restées en anglais.",
  "Aucune efficacité pédagogique n'est revendiquée : les essais ont été faits avec des apprenants simulés.",
];
