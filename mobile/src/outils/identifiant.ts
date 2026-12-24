/**
 * Identifiants aléatoires (MOBILE-2, 24/12/2026) : clés d'émission de recommandation et d'idempotence de soumission,
 * que le web tire de crypto.randomUUID(). Le moteur JavaScript du téléphone (Hermes) ne l'offre pas toujours :
 * on l'emploie s'il existe, sinon on tire un UUID version 4 avec Math.random. Ce ne sont pas des secrets (le jeton
 * de session vient du serveur) : il suffit qu'ils ne se répètent pas, ce que 122 bits aléatoires assurent en pratique.
 */

const MODELE = "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx";

/** UUID version 4 ; `alea` (nombres dans [0, 1[) remplace Math.random dans les tests. */
export function identifiantAleatoire(alea?: () => number): string {
  const natif = (globalThis as { crypto?: { randomUUID?: () => string } }).crypto?.randomUUID;
  if (!alea && natif) return natif.call((globalThis as { crypto?: unknown }).crypto);
  const tirer = alea ?? Math.random;
  return MODELE.replace(/[xy]/g, (marque) => {
    const r = Math.floor(tirer() * 16);
    return (marque === "x" ? r : (r & 0x3) | 0x8).toString(16);
  });
}
