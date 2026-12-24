/**
 * Textes des comptes : formulaire de connexion et d'inscription, menu du compte, page de profil (UI-2 et UI-3,
 * 22/12/2026). Aucune donnée personnelle n'est demandée : un pseudonyme et un mot de passe.
 */
import { MOT_DE_PASSE_LONGUEUR_MIN } from "../config";

export const ONGLET_CONNEXION = "Se connecter";
export const ONGLET_INSCRIPTION = "Créer un compte";

export const ETIQUETTE_PSEUDONYME = "Pseudonyme";
export const ETIQUETTE_MOT_DE_PASSE = "Mot de passe";
export const ETIQUETTE_CONFIRMATION = "Confirmer le mot de passe";
export const EXEMPLE_PSEUDONYME = "ex. renard-42";
export const AFFICHER_MOT_DE_PASSE = "Afficher";
export const MASQUER_MOT_DE_PASSE = "Masquer";

export const BOUTON_CONNEXION = "Se connecter";
export const BOUTON_CONNEXION_EN_COURS = "Connexion…";
export const BOUTON_INSCRIPTION = "Créer mon compte";
export const BOUTON_INSCRIPTION_EN_COURS = "Création du compte…";

export const AIDE_PSEUDONYME = "3 à 32 caractères : lettres sans accent, chiffres, « - » ou « _ ». Ni nom réel ni adresse électronique.";
export const AIDE_MOT_DE_PASSE = `Au moins ${MOT_DE_PASSE_LONGUEUR_MIN} caractères.`;
/**
 * Avertissement à l'inscription (MDP-1, 23/12/2026) : sans adresse électronique (aucune donnée personnelle), un mot
 * de passe oublié ne peut pas être récupéré ; le compte d'un binôme a déjà été perdu ainsi (journal, BDD-1).
 */
export const AVERTISSEMENT_RECUPERATION =
  "Notez bien votre mot de passe : sans adresse e-mail, il ne peut pas être récupéré, et vos progrès resteraient dans ce compte.";
export const NOTE_CONFIDENTIALITE =
  "Votre pseudonyme est unique : personne d'autre ne peut ouvrir votre carnet. Le mot de passe est chiffré (haché) sur le serveur et n'est jamais affiché.";

export const ERREUR_PSEUDONYME = "Pseudonyme invalide : " + AIDE_PSEUDONYME;
export const ERREUR_MOT_DE_PASSE_COURT = `Le mot de passe doit compter au moins ${MOT_DE_PASSE_LONGUEUR_MIN} caractères.`;
export const ERREUR_CONFIRMATION = "Les deux mots de passe ne sont pas identiques.";
export const ERREUR_PSEUDONYME_PRIS = "Ce pseudonyme est déjà pris : choisissez-en un autre, ou connectez-vous si c'est le vôtre.";
export const ERREUR_IDENTIFIANTS = "Pseudonyme ou mot de passe incorrect.";
export const ERREUR_TROP_DE_TENTATIVES = "Trop de tentatives : patientez quelques minutes avant de réessayer.";
export const SESSION_PERDUE = "Votre session a expiré ou a été fermée : reconnectez-vous pour continuer.";

export const MENU_SE_DECONNECTER = "Se déconnecter";
export const MENU_PROFIL = "Mon profil";

// ---------- page de profil (UI-3)
export const TITRE_PROFIL = "Mon profil";
export const CHARGEMENT_PROFIL = "Chargement de votre profil…";
export const SURTITRE_PROFIL = "Compte";
export const TITRE_COMPTE = "Mon compte";
export const LIBELLE_MEMBRE_DEPUIS = "Membre depuis le";
export const LIBELLE_SESSIONS = "Sessions ouvertes";
export const LIBELLE_MAITRISEES = "Compétences déclarées maîtrisées";
export const LIBELLE_REPONSES = "Réponses soumises";
export const NOTE_SESSIONS = "Une session par appareil ou navigateur connecté ; chacune expire d'elle-même.";
export const TITRE_OBJECTIF = "Mon objectif";
export const OBJECTIF_AUCUN = "Aucun objectif choisi : le tuteur choisit la prochaine compétence à travailler.";
export const OBJECTIF_CHOISI = "Compétence que vous avez choisi de travailler :";
export const BOUTON_LAISSER_TUTEUR = "Laisser le tuteur choisir";
export const BOUTON_CHOISIR_OBJECTIF = "Choisir sur ma carte";
export const TITRE_MOT_DE_PASSE = "Changer de mot de passe";
export const ETIQUETTE_ANCIEN = "Mot de passe actuel";
export const ETIQUETTE_NOUVEAU = "Nouveau mot de passe";
export const BOUTON_CHANGER = "Changer le mot de passe";
export const BOUTON_CHANGER_EN_COURS = "Modification…";
export const SUCCES_MOT_DE_PASSE = "Mot de passe changé. Vos autres sessions ont été fermées.";
export const ERREUR_ANCIEN = "Mot de passe actuel incorrect.";
// Carte « Sécurité » : textes dans textes/sessions.ts depuis SESSIONS-1 (23/12/2026).
export const TITRE_RACCOURCIS = "Raccourcis";
export const LIEN_PROGRESSION = "Voir ma progression";
export const LIEN_EXERCICE = "Reprendre un exercice";
