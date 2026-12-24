/**
 * En-tête User-Agent de l'application mobile (MOBILE-1, 24/12/2026) : « PFA08Mobile/<version> (<système>) ».
 * Le backend le reconnaît (backend/src/pfa08/comptes/sessions.py) et affiche « Application mobile · Android » dans
 * « Appareils connectés ». Rien d'autre n'est annoncé (ni modèle du téléphone, ni identifiant).
 * Fonction pure, sans import : testée par « npm run tester » (node --test).
 */

/** Système tel que React Native le nomme (Platform.OS), et si l'appareil Apple est une tablette. */
export function enTeteAppareil(version: string, systeme: string, tablette: boolean): string {
  const nom = systeme === "android" ? "Android" : systeme === "ios" ? (tablette ? "iPad" : "iPhone") : "inconnu";
  return `PFA08Mobile/${version} (${nom})`;
}
