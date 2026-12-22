/**
 * Textes du panneau d'aide de l'écran d'exercice (RAG-7, 20/12/2026).
 *
 * L'aide vient du tutoriel officiel de Python (corpus approuvé, cité) : le texte le dit, et dit aussi ce que l'aide
 * ne fait pas (elle ne donne pas la solution, ne juge pas le code, ne change pas l'estimation BKT).
 */
import type { NiveauAide } from "../types/api";

export const TITRE_AIDE = "Besoin d'un coup de pouce ?";

export const INTRODUCTION_AIDE =
  "Posez une question sur une notion de Python. Le tuteur répond par des extraits du tutoriel officiel, avec leurs références ; il ne donne pas la solution de l'exercice.";

export const ETIQUETTE_QUESTION = "Votre question";

export const EXEMPLE_QUESTION = "Par exemple : comment ajouter un élément à la fin d'une liste ?";

/** Niveaux proposés, dans l'ordre, avec leur libellé et une courte explication. */
export const NIVEAUX_AIDE: readonly { niveau: NiveauAide; libelle: string; detail: string }[] = [
  { niveau: "rappel", libelle: "Rappel", detail: "un court extrait" },
  { niveau: "indice", libelle: "Indice", detail: "un extrait un peu plus long" },
  { niveau: "explication", libelle: "Explication", detail: "plusieurs extraits" },
  { niveau: "correction", libelle: "Exemple détaillé", detail: "plusieurs extraits, sans la solution de l'exercice" },
];

export const BOUTON_AIDE = "Demander de l'aide";

export const BOUTON_AIDE_EN_COURS = "Recherche dans le tutoriel…";

export const TITRE_SOURCES = "Sources";

/** Mise en forme de la réponse (RAG-7 bis, 22/12/2026). */
export const PREFIXE_SECTION = "§";
export const BOUTON_COPIER = "Copier";
export const BOUTON_COPIE_FAIT = "Copié";
/** Durée d'affichage de « Copié » après une copie, en millisecondes. */
export const DUREE_COPIE_MS = 1500;

/** Nom lisible du document cité (identifiant du manifeste du corpus côté backend). */
export const NOMS_DOCUMENTS: Readonly<Record<string, string>> = {
  tutoriel_python_fr: "Tutoriel officiel de Python",
};

export const AVERTISSEMENT_AIDE =
  "Extraits choisis automatiquement : ils peuvent ne pas répondre exactement à votre question. Demander de l'aide ne change pas votre progression.";

// ---------- assistant flottant (UI-4, 22/12/2026)
export const BOUTON_OUVRIR_ASSISTANT = "Assistant";
export const INFOBULLE_OUVRIR_ASSISTANT = "Ouvrir l'assistant (raccourci : Alt + A)";
export const BOUTON_FERMER_ASSISTANT = "Fermer l'assistant";
export const BOUTON_EPINGLER = "Épingler";
export const BOUTON_DETACHER = "Détacher";
export const INFOBULLE_EPINGLER = "Garder l'assistant ouvert à côté de votre travail, sur tous les écrans";
export const INFOBULLE_DETACHER = "L'assistant se refermera quand vous changez d'écran ou appuyez sur Échap";
export const CONTEXTE_EXERCICE = "Question posée à propos de l'exercice";
export const CONTEXTE_AUCUN = "Question générale sur Python (aucun exercice ouvert).";
