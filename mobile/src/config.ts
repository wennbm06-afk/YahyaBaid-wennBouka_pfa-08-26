/**
 * Configuration de l'application mobile (MOBILE-1, 24/12/2026) : remplace frontend/src/config.ts partout (Metro,
 * metro.config.js). Mêmes réglages que le web (réexportés de frontend/src/reglages.ts : aucune valeur recopiée) ;
 * seule l'adresse de l'API change de source : EXPO_PUBLIC_URL_API (mobile/.env.local, non versionné), qu'Expo
 * inscrit dans l'application au démarrage du serveur de développement.
 */
export * from "../../frontend/src/reglages";

/** Adresse de l'API vue depuis le téléphone (ex. http://192.168.1.20:8000), sans barre oblique finale. */
export const URL_API: string = (process.env.EXPO_PUBLIC_URL_API ?? "").replace(/\/+$/, "");

/** Réglages propres au téléphone (éditeur de code) : reglagesMobile.ts. */
export * from "./reglagesMobile";
