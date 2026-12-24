/**
 * Dernier onglet choisi (MOBILE-3, 24/12/2026). L'assistant s'ouvre par-dessus les onglets : l'onglet affiché perd
 * alors le « focus » sans qu'on l'ait quitté. Pour joindre l'exercice ouvert à une question (comme le web, où seul
 * l'écran d'exercice le déclare), on retient donc l'onglet choisi en dernier, mis à jour par app/(onglets)/_layout.tsx.
 */
import { createContext, useContext } from "react";

export const ContexteOnglet = createContext<string | null>(null);

/** Nom de l'onglet choisi en dernier (« accueil », « exercice »…), ou null avant le premier affichage. */
export function useOngletCourant(): string | null {
  return useContext(ContexteOnglet);
}
