/**
 * Configuration de Metro pour l'application mobile (MOBILE-1, 24/12/2026).
 *
 * Code partagé : l'application importe tels quels des fichiers de l'interface web (frontend/src : types, textes,
 * appels de l'API, formats, règles d'affichage), pour qu'un texte, un type ou une route ne soit écrit qu'une fois.
 * Deux fichiers du web dépendent de Vite et sont REMPLACÉS par leur équivalent mobile, partout où ils sont importés :
 *   frontend/src/config.ts      -> mobile/src/config.ts      (adresse de l'API lue dans EXPO_PUBLIC_URL_API)
 *   frontend/src/api/client.ts  -> mobile/src/api/client.ts  (même contrat, en-tête de l'application)
 * Un paquet (react…) importé par un fichier de frontend/src est cherché comme s'il l'était depuis mobile/ : il reçoit
 * la copie de l'application, et non celle de frontend/node_modules (deux copies de React casseraient les hooks). Les
 * autres imports gardent la recherche habituelle (paquets imbriqués compris).
 */
const path = require("path");
const { getDefaultConfig } = require("expo/metro-config");

const RACINE_MOBILE = __dirname;
const SOURCES_WEB = path.resolve(RACINE_MOBILE, "../frontend/src");

/** Chemin comparable (Windows ne distingue pas la casse ; séparateurs normalisés). */
function cle(chemin) {
  const normal = path.normalize(chemin);
  return process.platform === "win32" ? normal.toLowerCase() : normal;
}

const REMPLACEMENTS = new Map([
  [cle(path.join(SOURCES_WEB, "config.ts")), path.join(RACINE_MOBILE, "src", "config.ts")],
  [cle(path.join(SOURCES_WEB, "api", "client.ts")), path.join(RACINE_MOBILE, "src", "api", "client.ts")],
]);

const config = getDefaultConfig(RACINE_MOBILE);
config.watchFolders = [SOURCES_WEB];
/** Vrai pour un import de paquet (« react », « @scope/x »), faux pour un chemin relatif ou absolu. */
function estPaquet(module) {
  return !module.startsWith(".") && !path.isAbsolute(module);
}

const ORIGINE_MOBILE = path.join(RACINE_MOBILE, "package.json");
config.resolver.resolveRequest = (contexte, module, plateforme) => {
  const depuisWeb = cle(contexte.originModulePath).startsWith(cle(SOURCES_WEB) + path.sep);
  const contexteUtilise = depuisWeb && estPaquet(module) ? { ...contexte, originModulePath: ORIGINE_MOBILE } : contexte;
  const resolution = contexte.resolveRequest(contexteUtilise, module, plateforme);
  if (resolution.type === "sourceFile") {
    const remplacant = REMPLACEMENTS.get(cle(resolution.filePath));
    if (remplacant) return { type: "sourceFile", filePath: remplacant };
  }
  return resolution;
};

module.exports = config;
