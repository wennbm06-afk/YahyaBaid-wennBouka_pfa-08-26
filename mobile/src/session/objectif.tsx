/**
 * Objectif choisi, partagé par les onglets du téléphone (MOBILE-2, 24/12/2026) : même règle que le web
 * (frontend/src/session/objectif.ts, useObjectif), stockage dans le trousseau chiffré au lieu du stockage local.
 * Un contexte, parce que la carte choisit l'objectif et que l'exercice et l'accueil le lisent.
 */
import { createContext, type ReactNode, useContext } from "react";

import { useObjectif } from "../../../frontend/src/session/objectif";
import { useSession } from "./session";
import { trousseau } from "./trousseau";

type ValeurObjectif = [string | null, (competence: string | null) => void];

const ContexteObjectif = createContext<ValeurObjectif | null>(null);

export function FournisseurObjectif({ children }: { children: ReactNode }) {
  const { session } = useSession();
  const valeur = useObjectif(session?.pseudonyme ?? null, trousseau);
  return <ContexteObjectif.Provider value={valeur}>{children}</ContexteObjectif.Provider>;
}

/** [objectif, choisir] : objectif choisi (null : le tuteur choisit) et fonction pour le changer. */
export function useObjectifCourant(): ValeurObjectif {
  const valeur = useContext(ContexteObjectif);
  if (!valeur) throw new Error("à utiliser sous FournisseurObjectif");
  return valeur;
}
