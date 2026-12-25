/**
 * Textes propres à l'application mobile (MOBILE-1, 24/12/2026). Tous les autres textes sont ceux du web
 * (frontend/src/textes), repris sans copie. MOBILE-2 et MOBILE-3 (24/12/2026) : onglets, éditeur, limite HTTP.
 */

export const TITRE_APPLICATION = "Tuteur Python";
export const TITRE_CONNEXION = "Mon carnet de Python";
export const CHAPO_CONNEXION = "Un exercice après l'autre, choisi pour vous par un tuteur.";
export const TITRE_ECRAN_ACCUEIL = "Mon carnet";
export const BOUTON_SE_DECONNECTER = "Se déconnecter";
export const CHARGEMENT_ACCUEIL = "Ouverture de votre carnet…";
export const BOUTON_REESSAYER = "Réessayer";

/**
 * Onglets (MOBILE-2) : libellés du menu du web (Accueil, Exercice, Progression, Profil) ; titre de chaque écran.
 */
export const ONGLETS = {
  accueil: { onglet: "Accueil", titre: TITRE_ECRAN_ACCUEIL },
  exercice: { onglet: "Exercice", titre: "Exercice" },
  progression: { onglet: "Progression", titre: "Ma progression" },
  profil: { onglet: "Profil", titre: "Mon profil" },
} as const;

/** Éditeur de code (MOBILE-2) : nom lu par le lecteur d'écran, et nom de la touche d'indentation. */
export const LIBELLE_EDITEUR = "Votre code Python";
export const LIBELLE_TOUCHE_INDENTATION = "Indenter";

/**
 * Limite propre au téléphone (MOBILE-3), ajoutée aux limites du démonstrateur dans Profil : en démonstration, l'API
 * est jointe en HTTP sur le Wi-Fi local (journal, MOBILE-1).
 */
export const LIMITE_HTTP =
  "Sur téléphone, l'application joint l'API en HTTP sur le Wi-Fi local : mot de passe et jeton de session circulent en clair sur ce réseau. Une mise en service réelle demanderait HTTPS.";

/**
 * Conseils du jour sur mobile : ceux du web parlent d'un raccourci clavier et d'un bouton de thème qui n'existent pas
 * ici. Chacun décrit une fonction réelle de l'application ou du compte (liste complétée à MOBILE-3).
 */
export const CONSEILS_MOBILE: readonly string[] = [
  "Votre compte est le même sur le téléphone et sur le site : vos réponses et votre carte vous suivent.",
  "Le bouton ☾ de la barre de titre passe l'application en mode sombre ; sans choix, elle suit le thème du téléphone.",
  "Dans l'assistant, « Épingler » le garde ouvert en bas de l'écran pendant que vous passez d'un onglet à l'autre.",
  "Dans Profil, « Appareils connectés » montre où votre compte est ouvert : ce téléphone y apparaît comme « Application mobile ».",
  "Au-dessus du clavier, la touche ⇥ indente votre code ; après une ligne qui finit par « : », la suivante s'indente toute seule.",
  "Le bouton Assistant, en haut de chaque écran, cherche la réponse dans le tutoriel officiel de Python et cite ses sources.",
  "Sur l'onglet Progression, touchez une compétence de la carte pour voir sa fiche et en faire votre objectif.",
  "Le mini-cours se rejoue à volonté : « Revoir le mini-cours », sous l'énoncé.",
];

/**
 * Assistant épinglé (ASSIST-2, 25/12/2026) : sur le téléphone, il reste ouvert en bas de l'écran, au-dessus des
 * onglets. Les libellés des boutons sont ceux du web ; les explications du web parlent de la touche Échap.
 */
export const AIDE_EPINGLER_MOBILE = "Garder l'assistant ouvert en bas de l'écran, sur tous les onglets";
export const AIDE_DETACHER_MOBILE = "L'assistant s'ouvrira par-dessus l'écran et se refermera quand vous revenez en arrière";
