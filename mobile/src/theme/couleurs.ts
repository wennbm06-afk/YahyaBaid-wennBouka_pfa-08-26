/**
 * Couleurs de l'application mobile (MOBILE-1, 24/12/2026) : les mêmes que l'interface web (frontend/src/styles/
 * theme.css pour le clair, sombre.css pour le sombre ; PALETTE-1 : action violette). Le thème suit celui du
 * téléphone. Une couleur changée sur le web doit l'être ici : React Native ne lit pas le CSS.
 */
import { useColorScheme } from "react-native";

export interface Couleurs {
  papier: string;
  papierFonce: string;
  carte: string;
  encre: string;
  encreDouce: string;
  trait: string;
  violet: string;
  violetFonce: string;
  violetPale: string;
  sauge: string;
  saugePale: string;
  miel: string;
  mielPale: string;
  lavande: string;
  lavandePale: string;
  /** Texte posé sur le violet d'un bouton principal. */
  surViolet: string;
}

const CLAIR: Couleurs = {
  papier: "#fbf6ee", papierFonce: "#f3eadc", carte: "#fffdf9", encre: "#2b2830", encreDouce: "#6d6672", trait: "#eadfce",
  violet: "#8a3fd1", violetFonce: "#6a2aa8", violetPale: "#efe2fa", sauge: "#4f9a78", saugePale: "#dcefe5",
  miel: "#e5a43a", mielPale: "#fbeccf", lavande: "#7467d0", lavandePale: "#ebe8fa", surViolet: "#ffffff",
};

const SOMBRE: Couleurs = {
  papier: "#17151b", papierFonce: "#221f27", carte: "#1f1c24", encre: "#ece6dc", encreDouce: "#a8a0ad", trait: "#363139",
  violet: "#c39af2", violetFonce: "#d7bbf7", violetPale: "#2f2440", sauge: "#6cc199", saugePale: "#1e3329",
  miel: "#f0b95a", mielPale: "#3a2f1b", lavande: "#a197f0", lavandePale: "#2a2640", surViolet: "#17151b",
};

/** Rayons des cartes et des boutons (--rayon et --rayon-petit du web). */
export const RAYONS = { carte: 20, petit: 12 } as const;

/** Couleurs du thème du téléphone (clair par défaut). */
export function useCouleurs(): Couleurs {
  return useColorScheme() === "dark" ? SOMBRE : CLAIR;
}

/**
 * Police des titres : Fraunces, comme le web (--police-titre), chargée par app/_layout.tsx depuis
 * @expo-google-fonts/fraunces (fichier inclus dans l'application, aucun appel réseau).
 */
export const POLICE_TITRE = "Fraunces_600SemiBold";
