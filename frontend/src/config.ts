/**
 * Configuration de l'interface apprenant : adresse de l'API, et réglages de reglages.ts réexportés (point d'entrée unique).
 *
 * L'adresse de l'API vient de l'environnement Vite (.env.development, ou .env.*.local non versionné) ;
 * les autres réglages sont des choix d'interface, regroupés dans reglages.ts pour n'avoir aucune valeur dispersée.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 * MOBILE-1 (24/12/2026) : les réglages purs sont dans reglages.ts, réexportés ici (les imports « ../config » ne
 * changent pas) ; ce fichier ne garde que l'adresse de l'API, lue par Vite. L'application mobile remplace ce seul
 * fichier par mobile/src/config.ts (Metro), qui réexporte les mêmes réglages : aucune valeur n'est recopiée.
 */
export * from "./reglages";

/** Lit une variable d'environnement Vite obligatoire ; échoue tôt et clairement si elle manque. */
function lireVariable(nom: string): string {
  const valeur = import.meta.env[nom] as string | undefined;
  if (!valeur) {
    throw new Error(`Variable d'environnement ${nom} absente : voir frontend/.env.example`);
  }
  return valeur.replace(/\/+$/, ""); // sans barre oblique finale, pour concaténer les chemins sans double « // »
}

/** Adresse de l'API du backend (ex. http://127.0.0.1:8000). */
export const URL_API: string = lireVariable("VITE_URL_API");
