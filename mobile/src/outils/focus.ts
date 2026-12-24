/**
 * Relecture au retour sur un onglet (MOBILE-2, 24/12/2026) : les onglets restent montés quand on en change ; sans
 * relecture, la carte ou l'accueil montreraient l'état d'avant le dernier exercice. Le premier affichage est déjà
 * chargé par useAppel : on ne relit qu'aux retours suivants.
 */
import { useFocusEffect } from "expo-router";
import { useCallback, useRef } from "react";

export function useRelireAuRetour(relancer: () => void): void {
  const premier = useRef(true);
  useFocusEffect(
    useCallback(() => {
      if (premier.current) premier.current = false;
      else relancer();
    }, [relancer]),
  );
}
