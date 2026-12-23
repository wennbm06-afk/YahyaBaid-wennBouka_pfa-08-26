/**
 * Textes de l'écran de bienvenue (ACCUEIL-1, 23/12/2026, demande du binôme) : montré une fois, juste après
 * l'inscription, pour dire à quoi sert le site et laisser choisir par où commencer.
 * Formulations prudentes : « connaissance estimée » (estimation BKT), et non « maîtrise ».
 */

export const SURTITRE_BIENVENUE = "Première visite";
/** {p} : pseudonyme de l'apprenant. */
export const TITRE_BIENVENUE = "Bienvenue, {p} !";
export const CHAPO_BIENVENUE =
  "Ici, vous apprenez Python pas à pas : une notion après l'autre, avec un tuteur qui choisit pour vous l'exercice suivant.";

export const TITRE_ETAPES = "Comment ça marche";

/** Une étape du parcours : titre court et explication en une ou deux phrases. */
export interface EtapeBienvenue {
  titre: string;
  texte: string;
}

export const ETAPES_BIENVENUE: readonly EtapeBienvenue[] = [
  {
    titre: "Un mini-cours, puis un exercice",
    texte: "Une courte animation présente la notion. Vous écrivez ensuite votre code Python dans l'éditeur.",
  },
  {
    titre: "Votre code est vérifié aussitôt",
    texte: "Des tests automatiques l'exécutent et vous disent si le résultat est juste.",
  },
  {
    titre: "Bloqué ? Vous n'êtes pas seul",
    texte:
      "L'assistant répond à vos questions à partir du tutoriel Python. Vous pouvez aussi voir la correction : l'exercice n'est alors plus compté, et vous validez la notion sur un exercice similaire.",
  },
  {
    titre: "La carte montre où vous en êtes",
    texte:
      "Le tuteur suit votre connaissance estimée de chaque compétence. Il vous fait finir la compétence commencée avant d'en ouvrir une autre, sauf si vous choisissez vous-même un objectif sur la carte.",
  },
];

export const TITRE_CHOIX = "Par où commencer ?";
export const BOUTON_TUTEUR = "Laisser le tuteur choisir";
export const NOTE_TUTEUR = "Le plus simple : il commence par les bases.";
export const BOUTON_CARTE = "Voir la carte des compétences";
export const NOTE_CARTE = "Pour choisir vous-même une compétence à travailler.";
