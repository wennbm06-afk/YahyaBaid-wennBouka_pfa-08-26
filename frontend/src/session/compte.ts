/**
 * Règles du formulaire de compte, sans affichage (MOBILE-1, 24/12/2026 : sorties de components/FormulaireCompte.tsx,
 * comportement inchangé) : partagées par l'interface web et l'application mobile.
 *
 * Les règles de saisie guident l'apprenant ; l'API seule fait foi (pseudonyme unique à la casse près : 409 ;
 * identifiants faux : 401 ; trop de tentatives : 429). Testées dans compte.test.ts.
 * MOBILE-3 (24/12/2026) : règles du changement de mot de passe (page Profil) ajoutées, sorties de pages/Profil.tsx.
 */
import { ErreurApi } from "../api/client";
import { MOT_DE_PASSE_LONGUEUR_MIN } from "../config";
import {
  ERREUR_ANCIEN,
  ERREUR_CONFIRMATION,
  ERREUR_IDENTIFIANTS,
  ERREUR_MOT_DE_PASSE_COURT,
  ERREUR_PSEUDONYME,
  ERREUR_PSEUDONYME_PRIS,
  ERREUR_TROP_DE_TENTATIVES,
} from "../textes/compte";
import { pseudonymeValide } from "./pseudonyme";

/** Onglet du formulaire : se connecter, ou créer un compte. */
export type ModeCompte = "connexion" | "inscription";

/** Ce que l'apprenant a saisi. */
export interface SaisieCompte {
  pseudonyme: string;
  motDePasse: string;
  confirmation: string;
}

/** Erreur de saisie à montrer avant tout appel à l'API, ou null si la saisie peut être envoyée. */
export function controlerSaisie(mode: ModeCompte, saisie: SaisieCompte): string | null {
  const inscription = mode === "inscription";
  if (!pseudonymeValide(saisie.pseudonyme.trim())) return ERREUR_PSEUDONYME;
  if (inscription && saisie.motDePasse.length < MOT_DE_PASSE_LONGUEUR_MIN) return ERREUR_MOT_DE_PASSE_COURT;
  if (inscription && saisie.motDePasse !== saisie.confirmation) return ERREUR_CONFIRMATION;
  return saisie.motDePasse === "" ? ERREUR_IDENTIFIANTS : null;
}

/** Message lisible pour une erreur de l'API des comptes. */
export function messageErreurCompte(erreur: unknown, mode: ModeCompte): string {
  if (erreur instanceof ErreurApi) {
    if (erreur.code === 409) return ERREUR_PSEUDONYME_PRIS;
    if (erreur.code === 401) return ERREUR_IDENTIFIANTS;
    if (erreur.code === 429) return ERREUR_TROP_DE_TENTATIVES;
    if (erreur.code === 422 && mode === "inscription") return erreur.message;
  }
  return erreur instanceof Error ? erreur.message : String(erreur);
}

/** Erreur de saisie d'un changement de mot de passe, ou null si la demande peut être envoyée. */
export function controlerChangement(nouveau: string, confirmation: string): string | null {
  if (nouveau.length < MOT_DE_PASSE_LONGUEUR_MIN) return ERREUR_MOT_DE_PASSE_COURT;
  if (nouveau !== confirmation) return ERREUR_CONFIRMATION;
  return null;
}

/** Message lisible pour une erreur du changement de mot de passe (401 : mot de passe actuel faux). */
export function messageErreurChangement(erreur: unknown): string {
  if (erreur instanceof ErreurApi && erreur.code === 401) return ERREUR_ANCIEN;
  return erreur instanceof Error ? erreur.message : String(erreur);
}
