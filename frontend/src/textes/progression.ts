/**
 * Textes de l'écran de progression, de la carte des compétences et des barres de connaissance estimée
 * (MOBILE-3, 24/12/2026) : sortis de pages/Progression.tsx, components/CarteCompetences.tsx et
 * components/BarreMaitrise.tsx, mot pour mot, pour être partagés avec l'application mobile.
 * Formulations prudentes : « connaissance estimée » (BKT) ; « déclarée maîtrisée » (décision du tuteur).
 */

export const CHARGEMENT_PROGRESSION = "Ouverture de votre carnet…";
/** {p} : pseudonyme. */
export const SURTITRE_PROGRESSION = "Carnet de {p}";
export const TITRE_PROGRESSION = "Votre progression";
export const CHIFFRE_DECLAREES = "déclarées maîtrisées par le tuteur";
export const CHIFFRE_TRAVAILLEES = "compétences travaillées";
export const CHIFFRE_SOUMISES = "réponses soumises";
export const CHIFFRE_JUSTES = "réponses justes";

export const TITRE_CARTE = "Votre carte des compétences";
/** {s} : seuil de décision en pourcentage. */
export const NOTE_CARTE =
  "Chaque anneau se remplit avec la connaissance estimée (modèle BKT) ; le tuteur déclare une compétence maîtrisée quand l'estimation atteint son seuil de décision ({s}). C'est une estimation, pas une mesure. Touchez une compétence pour voir sa fiche et, si vous le souhaitez, en faire votre objectif.";
export const ARIA_CARTE = "Carte des compétences du noyau, reliées par leurs prérequis";

/** État d'une compétence sur la carte. */
export const ETATS_CARTE = {
  maitrisee: "déclarée maîtrisée",
  "en-cours": "en cours",
  "a-priori": "pas encore travaillée",
} as const;
export const DRAPEAU_OBJECTIF = "objectif";
export const DRAPEAU_DEFI = "prochain défi";
export const LEGENDE_OBLIGATOIRE = "prérequis obligatoire";
export const LEGENDE_RECOMMANDE = "recommandé";
export const LEGENDE_PROPOSE = "prérequis proposé";
export const ARIA_OBJECTIF = ", votre objectif";
export const ARIA_PROPOSE = ", prérequis proposé";
export const ARIA_DEFI = ", prochain défi";
/** {n} : compteur « réussis/total ». */
export const ARIA_COMPTEUR = ", {n} exercices réussis";
/** {p} : liste des prérequis. */
export const FICHE_APPUI = " · s'appuie sur {p}";
export const BOUTON_TRAVAILLER_FICHE = "Travailler cette compétence";
export const BOUTON_LAISSER_FICHE = "Laisser le tuteur choisir";

export const TITRE_DETAIL = "Détail par compétence";
export const NOTE_DETAIL = "Pourcentage : connaissance estimée. Le trait vertical marque le seuil de décision du tuteur.";
/** Barre de connaissance estimée : {v} valeur, {e} état. */
export const BARRE_VALEUR = "{v} estimé · {e}";
export const BARRE_NON_TRAVAILLEE = "non travaillée (valeur a priori)";
export const BARRE_DECLAREE = "déclarée maîtrisée";
export const BARRE_EN_COURS = "en cours";
