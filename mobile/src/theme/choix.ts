/**
 * Thème clair ou sombre choisi sur le téléphone (THEME-2, 24/12/2026, demande du binôme) : mêmes règles que le web
 * (frontend/src/theme/theme.ts, THEME-1 : themeInitial, themeOppose ; même clé CLE_STOCKAGE_THEME). Le choix est
 * gardé dans le trousseau ; sans choix, l'application suit le thème du téléphone. Le choix est lu une seule fois
 * dans le trousseau puis gardé en mémoire : les couleurs sont relues à chaque affichage.
 */
import { useSyncExternalStore } from "react";
import { useColorScheme } from "react-native";

import { CLE_STOCKAGE_THEME } from "../../../frontend/src/reglages";
import { type Theme, themeInitial } from "../../../frontend/src/theme/theme";
import { trousseau } from "../session/trousseau";

export type { Theme };

let enMemoire: string | null | undefined;
let version = 0;
const abonnes = new Set<() => void>();

/** Le trousseau, lu une fois (null : aucun choix enregistré, ou trousseau illisible). */
const stockage = {
  getItem: (cle: string): string | null => {
    if (enMemoire === undefined) {
      try {
        enMemoire = trousseau.getItem(cle);
      } catch {
        enMemoire = null;
      }
    }
    return enMemoire;
  },
  setItem: (cle: string, valeur: string): void => {
    enMemoire = valeur;
    try {
      trousseau.setItem(cle, valeur);
    } catch {
      // trousseau indisponible : le thème vaut jusqu'à la fermeture de l'application
    }
  },
};

function sAbonner(f: () => void): () => void {
  abonnes.add(f);
  return () => abonnes.delete(f);
}

/** Thème affiché : le choix enregistré, sinon celui du téléphone ; relu à chaque changement. */
export function useTheme(): Theme {
  useSyncExternalStore(sAbonner, () => version);
  return themeInitial(stockage, useColorScheme() === "dark");
}

/** Enregistre le thème choisi et redessine l'application. */
export function choisirTheme(theme: Theme): void {
  stockage.setItem(CLE_STOCKAGE_THEME, theme);
  version += 1;
  abonnes.forEach((f) => f());
}
