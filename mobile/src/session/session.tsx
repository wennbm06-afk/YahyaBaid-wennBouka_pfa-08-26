/**
 * Session de l'apprenant sur mobile (MOBILE-1, 24/12/2026) : même rôle et mêmes règles que
 * frontend/src/session/session.tsx (UI-2), stockage dans le trousseau chiffré du téléphone au lieu du stockage local.
 * La session est fermée par « Se déconnecter » (aussi côté serveur), à son expiration, ou quand l'API refuse le jeton
 * (401 : fermée depuis un autre appareil, mot de passe changé, expirée).
 */
import { createContext, type ReactNode, useCallback, useContext, useEffect, useMemo, useState } from "react";

import { deconnecter } from "../../../frontend/src/api/comptes";
import { CLE_STOCKAGE_SESSION } from "../../../frontend/src/reglages";
import type { SessionPublique } from "../../../frontend/src/types/api";
import { definirJeton, reagirSessionPerdue } from "../api/client";
import { trousseau } from "./trousseau";

interface ValeurSession {
  session: SessionPublique | null;
  ouvrir: (session: SessionPublique) => void;
  fermer: () => Promise<void>;
  /** Vrai si la dernière session a été fermée par l'API ou par son expiration, pour le dire à l'apprenant. */
  perdue: boolean;
}

const ContexteSession = createContext<ValeurSession | null>(null);

function encoreValide(s: SessionPublique): boolean {
  return Date.parse(s.expire_le) > Date.now();
}

/** Session gardée, si elle a la bonne forme et n'a pas expiré. */
function lireSession(): SessionPublique | null {
  try {
    const s = JSON.parse(trousseau.getItem(CLE_STOCKAGE_SESSION) ?? "null") as SessionPublique | null;
    if (s && typeof s.pseudonyme === "string" && typeof s.jeton === "string" && typeof s.expire_le === "string" && encoreValide(s)) {
      return s;
    }
  } catch {
    // valeur illisible : on repart sans session
  }
  trousseau.removeItem(CLE_STOCKAGE_SESSION);
  return null;
}

export function FournisseurSession({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<SessionPublique | null>(() => {
    const s = lireSession();
    definirJeton(s?.jeton ?? null); // posé dès le premier rendu : les premiers appels portent déjà le jeton
    return s;
  });
  const [perdue, setPerdue] = useState(false);

  const oublier = useCallback(() => {
    trousseau.removeItem(CLE_STOCKAGE_SESSION);
    definirJeton(null);
    setSession(null);
  }, []);

  const ouvrir = useCallback((s: SessionPublique) => {
    trousseau.setItem(CLE_STOCKAGE_SESSION, JSON.stringify(s));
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

  useEffect(() => {
    if (!session) return;
    const reste = Date.parse(session.expire_le) - Date.now();
    const minuteur = setTimeout(() => {
      setPerdue(true);
      oublier();
    }, Math.max(0, Math.min(reste, 2 ** 31 - 1)));
    return () => clearTimeout(minuteur);
  }, [session, oublier]);

  const valeur = useMemo(() => ({ session, ouvrir, fermer, perdue }), [session, ouvrir, fermer, perdue]);
  return <ContexteSession.Provider value={valeur}>{children}</ContexteSession.Provider>;
}

export function useSession(): ValeurSession {
  const valeur = useContext(ContexteSession);
  if (!valeur) throw new Error("useSession doit être utilisé sous FournisseurSession");
  return valeur;
}
