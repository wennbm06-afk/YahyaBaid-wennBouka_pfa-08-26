/**
 * Tracés des pictogrammes (VITRINE-1, 23/12/2026 ; données sorties de components/IconeVitrine.tsx le 24/12/2026,
 * MOBILE-2, tracés inchangés) : données pures, dessinées par le web (IconeVitrine, SVG) et par l'application mobile
 * (react-native-svg). Grille de 24 × 24, trait de 1,8, extrémités arrondies, sans remplissage.
 * « accueil » et « profil » ajoutés pour la barre de navigation du mobile ; « punaise » (tracé de la punaise de
 * components/AssistantFlottant.tsx) pour l'assistant épinglé du mobile (ASSIST-2, 25/12/2026).
 */

export type NomIcone =
  | "cours" | "code" | "aide" | "carte" | "historique" | "lune" | "defi" | "etoile" | "conseil" | "accueil" | "profil" | "punaise";

export interface Trace {
  chemins: readonly string[];
  cercles?: readonly { cx: number; cy: number; r: number }[];
}

export const TRACES: Readonly<Record<NomIcone, Trace>> = {
  cours: { chemins: ["M4 5.5C6.5 4.5 9.5 4.5 12 6c2.5-1.5 5.5-1.5 8-.5v13c-2.5-1-5.5-1-8 .5-2.5-1.5-5.5-1.5-8-.5zM12 6v13.5"] },
  code: { chemins: ["M8.5 8 4.5 12l4 4M15.5 8l4 4-4 4M13.5 5.5l-3 13"] },
  aide: { chemins: ["M4 5h16v10H9l-5 4zM8 9h8M8 12h5"] },
  carte: {
    chemins: ["M7.3 15 10.8 9M13.6 8.7l3.2 4.5"],
    cercles: [{ cx: 6, cy: 17, r: 2.4 }, { cx: 12, cy: 7, r: 2.4 }, { cx: 18, cy: 15, r: 2.4 }],
  },
  historique: { chemins: ["M4.5 12a7.5 7.5 0 1 0 2.2-5.3M4.5 4.5v3.6h3.6M12 8v4.5l3 2"] },
  lune: { chemins: ["M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5z"] },
  defi: { chemins: ["M6 20V4.5M6 5h11l-2.5 4L17 13H6"] },
  etoile: { chemins: ["m12 4 2.4 5 5.4.6-4 3.7 1.1 5.4L12 16l-4.9 2.7 1.1-5.4-4-3.7 5.4-.6z"] },
  conseil: { chemins: ["M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"] },
  accueil: { chemins: ["M4 11 12 4l8 7M6 9.5V20h4.5v-5.5h3V20H18V9.5"] },
  profil: { chemins: ["M5 20c1.2-3.6 4-5.5 7-5.5s5.8 1.9 7 5.5"], cercles: [{ cx: 12, cy: 8, r: 3.6 }] },
  punaise: { chemins: ["M9 3h6l-1 6 3 3H7l3-3zM12 12v9"] },
};
