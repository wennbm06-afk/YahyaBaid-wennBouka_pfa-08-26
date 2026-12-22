/**
 * Session de l'apprenant (étape UI-2, 22/12/2026) : compte connecté, jeton, ouverture et fermeture.
 *
 * Rôle : seul module qui lit ou écrit la session dans le navigateur (localStorage, CLE_STOCKAGE_SESSION). Le jeton
 * est confié au client HTTP (api/client.ts) pour être joint à chaque requête. La session est fermée :
 *   * par « Se déconnecter » (la session est aussi fermée côté serveur) ;
 *   * quand son expiration est passée (vérifiée au chargement et à chaque rendu) ;
 *   * quand l'API refuse le jeton (401 : session fermée ailleurs, mot de passe changé, expirée).
 * Remplace le pseudonyme seul d'avant les comptes : l'ancienne clé est effacée, elle n'ouvre plus rien.
 */
import { createContext, type ReactNode, useCallback, useContext, useEffect, useMemo, useState } from "react";

import { definirJeton, reagirSessionPerdue } from "../api/client";
import { deconnecter } from "../api/comptes";
import { CLE_STOCKAGE_PSEUDONYME, CLE_STOCKAGE_SESSION } from "../config";
import type { SessionPublique } from "../types/api";

interface ValeurSession {
  /** Session ouverte, ou null (personne n'est connecté). */
  session: SessionPublique | null;
  /** Garde une session reçue de l'API (inscription ou connexion). */
  ouvrir: (session: SessionPublique) => void;
  /** Ferme la session (côté serveur si possible, toujours dans le navigateur). */
  fermer: () => Promise<void>;
  /** Vrai si la dernière session a été fermée par l'API (expirée ou fermée ailleurs), pour le dire à l'apprenant. */
  perdue: boolean;
}

const ContexteSession = createContext<ValeurSession | null>(null);

function encoreValide(s: SessionPublique): boolean {
  return Date.parse(s.expire_le) > Date.now();
}

/** Lit la session gardée, si elle a la bonne forme et n'a pas expiré ; efface l'ancienne clé du pseudonyme seul. */
function lireSession(): SessionPublique | null {
  window.localStorage.removeItem(CLE_STOCKAGE_PSEUDONYME);
  try {
    const s = JSON.parse(window.localStorage.getItem(CLE_STOCKAGE_SESSION) ?? "null") as SessionPublique | null;
    if (s && typeof s.pseudonyme === "string" && typeof s.jeton === "string" && typeof s.expire_le === "string" && encoreValide(s)) {
      return s;
    }
  } catch {
    // valeur illisible : on repart sans session
  }
  window.localStorage.removeItem(CLE_STOCKAGE_SESSION);
  return null;
}

/** Fournit la session à toute l'application (monté dans main.tsx). */
export function FournisseurSession({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<SessionPublique | null>(() => {
    const s = lireSession();
    definirJeton(s?.jeton ?? null); // posé dès le premier rendu : les premiers appels portent déjà le jeton
    return s;
  });
  const [perdue, setPerdue] = useState(false);

  const oublier = useCallback(() => {
    window.localStorage.removeItem(CLE_STOCKAGE_SESSION);
    definirJeton(null);
    setSession(null);
  }, []);

  const ouvrir = useCallback((s: SessionPublique) => {
    window.localStorage.setItem(CLE_STOCKAGE_SESSION, JSON.stringify(s));
    definirJeton(s.jeton);
    setPerdue(false);
    setSession(s);
  }, []);

  const fermer = useCallback(async () => {
    try {
      await deconnecter();
    } catch {
      // serveur injoignable : la session expirera d'elle-même ; on la ferme quand même ici
    }
    oublier();
  }, [oublier]);

  useEffect(() => {
    reagirSessionPerdue(() => {
      setPerdue(true);
      oublier();
    });
    return () => reagirSessionPerdue(null);
  }, [oublier]);

  // Expiration pendant que l'onglet est ouvert : la session est fermée à l'heure dite.
  useEffect(() => {
    if (!session) return;
    const reste = Date.parse(session.expire_le) - Date.now();
    const minuteur = window.setTimeout(() => {
      setPerdue(true);
      oublier();
    }, Math.max(0, Math.min(reste, 2 ** 31 - 1)));
    return () => window.clearTimeout(minuteur);
  }, [session, oublier]);

  const valeur = useMemo(() => ({ session, ouvrir, fermer, perdue }), [session, ouvrir, fermer, perdue]);
  return <ContexteSession.Provider value={valeur}>{children}</ContexteSession.Provider>;
}

/** Session courante et actions ; à utiliser sous FournisseurSession. */
export function useSession(): ValeurSession {
  const valeur = useContext(ContexteSession);
  if (!valeur) throw new Error("useSession doit être utilisé sous FournisseurSession");
  return valeur;
}
