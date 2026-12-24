/**
 * Textes de l'accueil de l'apprenant connecté, page « /accueil » (ACCUEIL-2, 23/12/2026, demande du binôme : « la
 * page d'accueil ne doit pas apparaître que lors d'une nouvelle connexion »). On y arrive après chaque connexion :
 * « Bienvenue » la première fois (avec le mode d'emploi ouvert), « Bonjour » ou « Bonsoir » ensuite.
 * Formulations prudentes : « connaissance estimée », « déclarée maîtrisée par le tuteur ».
 */

/** {p} : pseudonyme. */
export const SALUT_JOUR = "Bonjour, {p}";
export const SALUT_SOIR = "Bonsoir, {p}";
/** Heures (locales) entre lesquelles on dit « Bonjour » ; « Bonsoir » en dehors. */
export const HEURES_JOUR = { debut: 5, fin: 18 } as const;
export const CHAPO_RETOUR = "Content de vous revoir. Voici où vous en êtes, et ce que le tuteur vous propose.";
export const SURTITRE_ACCUEIL = "Votre carnet";
export const SURTITRE_PREMIERE = "Première visite";

export const TITRE_DEFI = "Votre prochain défi";
export const BOUTON_RELEVER = "Relever le défi";
export const BOUTON_CARTE = "Choisir sur la carte";
export const DEFI_TERMINE = "Le tuteur déclare maîtrisées toutes les compétences du noyau. Bravo !";
export const DEFI_OBJECTIF_ATTEINT = "Votre objectif est déclaré maîtrisé : choisissez-en un autre sur la carte, ou laissez le tuteur choisir.";
export const DEFI_AUCUN = "Aucun exercice n'est accessible pour le moment.";
/** {o} : objectif choisi. */
export const DEFI_OBJECTIF = "Objectif choisi : {o}";

export const TITRE_PARCOURS = "Votre parcours";
export const LIBELLE_MAITRISEES = "déclarées maîtrisées";
export const LIBELLE_TRAVAILLEES = "compétences travaillées";
export const LIBELLE_JUSTES = "réponses justes";
/** {c} : compétence ; {v}, {t} : exercices réussis et total. */
export const AVANCEMENT_EN_COURS = "{c} : {v} exercice(s) réussi(s) sur {t}";
export const LIEN_CARTE = "Voir ma carte";

export const TITRE_DERNIERE = "Votre dernière réponse";
export const AUCUNE_REPONSE = "Votre première réponse apparaîtra ici.";
export const LIEN_HISTORIQUE = "Revoir mes réponses";

export const TITRE_CONSEIL = "Le conseil du jour";
/** Un conseil par jour (rang du jour dans l'année, modulo la liste) : chacun décrit une fonction réelle. */
export const CONSEILS: readonly string[] = [
  "Alt + A ouvre l'assistant depuis n'importe quel écran. Épinglez-le pour le garder à côté de votre code.",
  "Bloqué ? Voir la correction est permis : l'exercice n'est plus compté, et vous validez la notion sur un exercice similaire.",
  "Sur la carte, touchez une compétence : le tuteur vous dit quel exercice il vous proposerait, et pourquoi.",
  "Dans votre profil, le filtre « À revoir » ne garde que les réponses qui n'ont pas passé les tests.",
  "Le mini-cours se rejoue à volonté, et sa vitesse se règle : 1×, 1,5× ou 2×.",
  "Le soir, passez en mode sombre avec le bouton en haut de l'écran.",
  "Une session ouverte sur un autre appareil ? Fermez-la depuis votre profil, carte « Appareils connectés ».",
];

export const RESUME_MODE_EMPLOI = "Revoir comment ça marche";
