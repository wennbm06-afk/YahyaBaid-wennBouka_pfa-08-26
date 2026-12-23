/**
 * Textes de « Pourquoi cet exercice ? » (MOTIV-1, 22/12/2026, demande du binôme : « une raison captivante, comme une
 * motivation en texte, pas des probabilités et des statistiques »).
 *
 * Chaque phrase traduit un élément réel de la justification du tuteur (justification/motivation.ts) : rien n'est
 * inventé, seuls les chiffres sont remplacés par des mots. Le détail du calcul reste consultable, replié.
 * {c} : nom de la compétence ; {p} : liste de compétences ; {o} : nom de l'objectif ; {r} : exercices restants, en
 * lettres (PARCOURS-1, 22/12/2026).
 */

export const TITRE_POURQUOI = "Pourquoi cet exercice ?";

export const ACCROCHE_DECOUVERTE = "Place à une nouvelle notion : {c}";
export const ACCROCHE_PROGRES = "Vous êtes en bonne voie sur {c}";
export const ACCROCHE_PRESQUE = "Dernière ligne droite sur {c}";

export const PHRASE_DECOUVERTE =
  "Vous n'avez encore presque rien fait sur cette notion : c'est le meilleur moment pour la découvrir, pas à pas.";
export const PHRASE_PROGRES = "Vous avez déjà commencé : cet exercice va consolider ce que vous savez faire.";
export const PHRASE_PRESQUE = "Encore un peu de pratique, et le tuteur pourra considérer cette notion comme acquise.";

export const PHRASE_BASES = "Vous avez déjà les bases qu'il faut : {p}.";
export const PHRASE_BASES_FRAGILES = "Il fait aussi appel à {p} : vous les renforcerez en chemin.";
export const PHRASE_NIVEAU = "La difficulté est choisie pour votre niveau actuel : un vrai défi, mais à votre portée.";
export const PHRASE_PLUS_FACILE = "Un exercice un peu plus accessible, pour avancer en confiance.";
export const PHRASE_VARIER =
  "Après quelques essais difficiles, on change d'angle : revenir avec un regard neuf aide souvent à débloquer.";
export const PHRASE_OBJECTIF = "Chaque exercice réussi vous rapproche de votre objectif : {o}.";
export const PHRASE_PARCOURS = "On termine d'abord {c} avant de passer à la suite : {r} à réussir pour la boucler.";
/** Exercices restants en lettres (index = nombre) ; au-delà, le chiffre est écrit tel quel. */
export const RESTANTS = ["aucun exercice", "plus qu'un exercice", "encore deux exercices", "encore trois exercices"];
export const PHRASE_HASARD = "Le tuteur a tiré cet exercice au hasard parmi ceux qui vous sont accessibles, pour varier.";

export const RESUME_DETAIL = "Comment le tuteur a choisi (détail du calcul)";

/**
 * Note sous la carte selon la compétence touchée (POURQUOI-1, 23/12/2026) : {c} : identifiant et nom de la
 * compétence. L'aperçu n'enregistre rien : la phrase le dit au conditionnel.
 */
export const PREAMBULE_SELECTION = "Si vous travaillez {c}, voici l'exercice que le tuteur vous proposerait, et pourquoi :";
export const CHARGEMENT_SELECTION = "Le tuteur regarde cette compétence…";
export const BOUTON_TRAVAILLER = "Travailler cette compétence";
export const BOUTON_RELEVER = "Relever le défi";
