/**
 * Textes du parcours sur la carte (PARCOURS-1, 22/12/2026) : compétence quittée avant d'en avoir réussi tous les
 * exercices, par le choix d'un objectif. Le compteur « réussis / total » vient de GET /etat (avancement).
 */

export const LIBELLE_INCOMPLETE = "incomplète";
export const LEGENDE_INCOMPLETE = "incomplète (exercices restants)";
/** {v} : exercices réussis ; {t} : total. */
export const FICHE_AVANCEMENT = "Exercices réussis : {v} sur {t}";
export const FICHE_INCOMPLETE = "Vous l'avez quittée avant de la finir : le tuteur vous y ramènera quand vous lui rendrez la main.";

/**
 * Fin d'une compétence (FIN-1, 23/12/2026) : tous les exercices de la banque sont réussis. Ce n'est pas la
 * décision « maîtrisée » du tuteur (estimation BKT au-dessus du seuil) : le message distingue les deux.
 * {c} : compétence ; {t} : nombre d'exercices.
 */
export const TITRE_TERMINEE = "Compétence bouclée !";
export const TEXTE_TERMINEE = "Vous avez réussi les {t} exercices de {c}.";
export const TEXTE_TERMINEE_MAITRISEE = "Et le tuteur la déclare maîtrisée.";
export const TEXTE_TERMINEE_ESTIMATION =
  "Le tuteur ne la déclare pas encore maîtrisée : son estimation doit encore atteindre le seuil, il pourra vous la reproposer.";
export const TEXTE_TERMINEE_SUITE = "Au prochain exercice, le tuteur vous propose la suite.";
export const LIEN_TERMINEE_CARTE = "Voir ma carte";
