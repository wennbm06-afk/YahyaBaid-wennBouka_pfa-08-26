/**
 * Thème clair ou sombre (THEME-1, 22/12/2026, demande du binôme) : choix gardé dans le stockage local ; sans choix,
 * on suit la préférence du système (prefers-color-scheme). Le thème est posé sur <html data-theme="…"> ; les
 * couleurs sombres sont dans styles/sombre.css. Les composants qui ne lisent pas le CSS (l'éditeur Monaco)
 * s'abonnent aux changements par useTheme().
 */
import { useSyncExternalStore } from "react";

import { CLE_STOCKAGE_THEME } from "../config";

export type Theme = "clair" | "sombre";

/** Stockage minimal utilisé (le localStorage du navigateur ; un faux dans les tests). */
export interface StockageTheme {
  getItem(cle: string): string | null;
  setItem(cle: string, valeur: string): void;
}

/** Thème à l'ouverture : le choix enregistré s'il est valide, sinon la préférence du système. */
export function themeInitial(stockage: StockageTheme | null, systemePrefereSombre: boolean): Theme {
  const enregistre = stockage?.getItem(CLE_STOCKAGE_THEME);
  if (enregistre === "clair" || enregistre === "sombre") return enregistre;
  return systemePrefereSombre ? "sombre" : "clair";
}

/** L'autre thème (bouton bascule). */
export function themeOppose(theme: Theme): Theme {
  return theme === "sombre" ? "clair" : "sombre";
}

/** Ce que le thème touche sur la page : <html> (un objet simple dans les tests, sans navigateur). */
export interface RacineTheme {
  dataset: { theme?: string };
  style: { colorScheme: string };
}

const abonnes = new Set<() => void>();

/** Thème affiché en ce moment (lu sur <html>). */
export function themeCourant(racine: RacineTheme = document.documentElement): Theme {
  return racine.dataset.theme === "sombre" ? "sombre" : "clair";
}

/** Pose le thème sur la page (et prévient les abonnés) ; l'enregistre si un stockage est donné. */
export function appliquerTheme(theme: Theme, stockage: StockageTheme | null = null,
                               racine: RacineTheme = document.documentElement): void {
  racine.dataset.theme = theme;
  racine.style.colorScheme = theme === "sombre" ? "dark" : "light";
  try {
    stockage?.setItem(CLE_STOCKAGE_THEME, theme);
  } catch {
    // stockage plein ou interdit (navigation privée) : le thème vaut pour cette visite seulement
  }
  abonnes.forEach((f) => f());
}

/** Au démarrage (main.tsx), avant le premier rendu, pour éviter un éclair du mauvais thème. */
export function initialiserTheme(): void {
  const prefere = typeof window.matchMedia === "function" && window.matchMedia("(prefers-color-scheme: dark)").matches;
  appliquerTheme(themeInitial(window.localStorage, prefere));
}

function sAbonner(f: () => void): () => void {
  abonnes.add(f);
  return () => abonnes.delete(f);
}

/** Thème courant, relu à chaque changement. */
export function useTheme(): Theme {
  return useSyncExternalStore(sAbonner, () => themeCourant());
}
