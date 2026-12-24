/**
 * Textes propres à l'application mobile (MOBILE-1, 24/12/2026). Tous les autres textes sont ceux du web
 * (frontend/src/textes), repris sans copie.
 */

export const TITRE_APPLICATION = "Tuteur Python";
export const TITRE_CONNEXION = "Mon carnet de Python";
export const CHAPO_CONNEXION = "Un exercice après l'autre, choisi pour vous par un tuteur.";
export const TITRE_ECRAN_ACCUEIL = "Mon carnet";
export const BOUTON_SE_DECONNECTER = "Se déconnecter";
export const CHARGEMENT_ACCUEIL = "Ouverture de votre carnet…";
export const BOUTON_REESSAYER = "Réessayer";

/** L'exercice arrive à l'étape MOBILE-2 : on le dit plutôt que d'afficher un bouton qui ne mène nulle part. */
export const NOTE_EXERCICE_A_VENIR =
  "Les exercices arrivent dans la prochaine version de l'application. En attendant, faites-les sur le site : votre compte et vos progrès sont les mêmes.";

/**
 * Conseils du jour sur mobile : ceux du web parlent d'un raccourci clavier et d'un bouton de thème qui n'existent pas
 * ici. Chacun décrit une fonction réelle de l'application ou du compte ; la liste grandira avec MOBILE-2 et MOBILE-3.
 */
export const CONSEILS_MOBILE: readonly string[] = [
  "Votre compte est le même sur le téléphone et sur le site : vos réponses et votre carte vous suivent.",
  "Le thème de l'application suit celui de votre téléphone : passez-le en mode sombre le soir.",
  "Sur le site, la page Profil montre vos appareils connectés : ce téléphone y apparaît comme « Application mobile ».",
];
