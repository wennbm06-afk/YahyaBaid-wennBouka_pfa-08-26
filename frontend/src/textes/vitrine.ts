/**
 * Textes de la vitrine publique, page « / » avant toute connexion (VITRINE-1, 23/12/2026, demande du binôme : « fais
 * la page d'accueil avec le message de bienvenue, sois créatif, rends l'application plus attractive »).
 * Chaque promesse décrit une fonction réelle du démonstrateur ; aucun chiffre de résultat n'est avancé.
 * Formulations prudentes : « connaissance estimée », « isolation par processus ».
 */

export const SURTITRE_VITRINE = "Tuteur pédagogique · Python";
export const TITRE_VITRINE_DEBUT = "Apprendre Python,";
export const TITRE_VITRINE_ACCENT = "une compétence";
export const TITRE_VITRINE_FIN = "après l'autre.";
export const CHAPO_VITRINE =
  "Un tuteur qui vous propose, à chaque pas, l'exercice qui vous convient : un mini-cours pour découvrir, votre code vérifié aussitôt, de l'aide quand vous bloquez, et une carte pour voir le chemin parcouru.";
export const BOUTON_COMMENCER = "Créer mon compte";
export const BOUTON_DEJA_COMPTE = "J'ai déjà un compte";
export const BOUTON_RECONNEXION = "Me connecter";
export const BOUTON_NOUVEAU_COMPTE = "Créer un autre compte";
export const NOTE_VITRINE = "Un pseudonyme et un mot de passe suffisent · aucune donnée personnelle";

export const TITRE_FONCTIONS = "Ce qui vous attend";

/** Une fonction mise en avant : pictogramme (nom d'icône de components/IconeVitrine), titre et explication. */
export interface FonctionVitrine {
  icone: "cours" | "code" | "aide" | "carte" | "historique" | "lune";
  titre: string;
  texte: string;
}

export const FONCTIONS_VITRINE: readonly FonctionVitrine[] = [
  { icone: "cours", titre: "Des mini-cours animés", texte: "Chaque notion s'ouvre sur une courte animation, citée mot pour mot du tutoriel officiel de Python." },
  { icone: "code", titre: "Votre code vérifié aussitôt", texte: "Écrivez dans un vrai éditeur ; des tests automatiques l'exécutent, avec une isolation par processus." },
  { icone: "aide", titre: "Un assistant qui cite ses sources", texte: "Posez votre question : la réponse vient du tutoriel, avec la section d'où elle est tirée, ou l'assistant dit qu'il ne sait pas." },
  { icone: "carte", titre: "La carte de vos compétences", texte: "Quinze notions reliées par leurs prérequis : voyez où vous en êtes et choisissez, si vous voulez, votre prochain objectif." },
  { icone: "historique", titre: "Vos réponses gardées", texte: "Relisez votre code, revoyez vos erreurs : l'historique est dans votre profil." },
  { icone: "lune", titre: "Clair ou sombre", texte: "Travaillez le soir sans vous fatiguer les yeux : un clic suffit." },
];

export const TITRE_HONNETE = "Un prototype, et il le dit";
export const TEXTE_HONNETE =
  "Les pourcentages sont des estimations d'un modèle (BKT), pas une mesure de vos connaissances. Ce tuteur est un projet de fin d'année, en cours d'évaluation.";

export const TITRE_APPEL = "Prêt pour votre première ligne de Python ?";
export const TEXTE_APPEL = "Le tuteur commence par les bases : les variables. Il vous suffit de créer un compte.";
