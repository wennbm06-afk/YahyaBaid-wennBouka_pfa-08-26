/**
 * Pour le seul contrôle des types (MOBILE-1, 24/12/2026) : frontend/src/config.ts lit import.meta.env (Vite). Metro
 * remplace ce fichier par mobile/src/config.ts (metro.config.js), il n'est donc jamais exécuté ici ; TypeScript, qui
 * ne connaît pas ce remplacement, le vérifie quand même : cette déclaration lui suffit.
 */
interface ImportMetaEnv {
  readonly [cle: string]: string | undefined;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
