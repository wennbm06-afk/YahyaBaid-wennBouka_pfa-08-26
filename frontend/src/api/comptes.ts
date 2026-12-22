/**
 * Appels de l'API des comptes (étape UI-2, 22/12/2026) : inscription, connexion, déconnexion, profil.
 *
 * Seul module, avec api/tuteur.ts, qui nomme les routes du backend. Le mot de passe ne fait que passer : il n'est
 * gardé nulle part dans le navigateur. Le jeton reçu est confié à session/session.tsx.
 */
import type { ProfilPublic, SessionPublique } from "../types/api";
import { requete } from "./client";

/** Crée un compte (pseudonyme unique) et ouvre sa première session ; 409 si le pseudonyme est pris. */
export function inscrire(pseudonyme: string, motDePasse: string): Promise<SessionPublique> {
  return requete<SessionPublique>("/comptes", { methode: "POST", corps: { pseudonyme, mot_de_passe: motDePasse } });
}

/** Ouvre une session ; 401 si les identifiants sont faux, 429 après trop d'échecs. */
export function connecter(pseudonyme: string, motDePasse: string): Promise<SessionPublique> {
  return requete<SessionPublique>("/sessions", { methode: "POST", corps: { pseudonyme, mot_de_passe: motDePasse } });
}

/** Ferme la session courante côté serveur. */
export function deconnecter(): Promise<null> {
  return requete<null>("/sessions/deconnexion", { methode: "POST" });
}

/** Profil du compte connecté. */
export function lireProfil(): Promise<ProfilPublic> {
  return requete<ProfilPublic>("/moi");
}

/** Change le mot de passe ; les autres sessions du compte sont fermées. */
export function changerMotDePasse(ancien: string, nouveau: string): Promise<null> {
  return requete<null>("/moi/mot-de-passe", { methode: "POST", corps: { ancien, nouveau } });
}

/** Ferme toutes les sessions du compte, celle-ci comprise. */
export function deconnecterPartout(): Promise<null> {
  return requete<null>("/moi/deconnexion-partout", { methode: "POST" });
}
