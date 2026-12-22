/**
 * Client HTTP générique : envoie une requête au backend et transforme les erreurs en ErreurApi.
 *
 * Rôle : le seul endroit où fetch est appelé (avec api/tuteur.ts, qui l'utilise). Aucune page ni aucun
 * composant n'appelle fetch directement : le frontend ne parle au backend que par l'API HTTP.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 * UI-2 (22/12/2026) : le jeton de la session ouverte est joint à chaque requête (en-tête Authorization) ; une réponse
 * 401 alors qu'un jeton était joint signale une session expirée ou fermée ailleurs (rappel surSessionPerdue).
 */
import { URL_API } from "../config";

/** Jeton de la session ouverte (posé par session/session.tsx), ou null. */
let jetonCourant: string | null = null;
/** Appelé quand l'API refuse le jeton joint (401) : l'interface ferme alors la session. */
let surSessionPerdue: (() => void) | null = null;

/** Pose (ou retire, avec null) le jeton joint aux requêtes. */
export function definirJeton(jeton: string | null): void {
  jetonCourant = jeton;
}

/** Enregistre la réaction à une session refusée par l'API (une seule à la fois). */
export function reagirSessionPerdue(rappel: (() => void) | null): void {
  surSessionPerdue = rappel;
}

/** Erreur d'appel à l'API : code HTTP (0 si le serveur est injoignable) et message lisible. */
export class ErreurApi extends Error {
  readonly code: number;

  constructor(code: number, message: string) {
    super(message);
    this.name = "ErreurApi";
    this.code = code;
  }
}

/**
 * Extrait un message lisible d'une réponse d'erreur FastAPI : detail est soit une chaîne (HTTPException),
 * soit une liste d'erreurs de validation Pydantic (422).
 */
function messageErreur(corps: unknown, code: number): string {
  const detail = (corps as { detail?: unknown } | null)?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((e: { msg?: string; loc?: unknown[] }) => `${(e.loc ?? []).join(".")} : ${e.msg ?? ""}`).join(" ; ");
  }
  return `erreur HTTP ${code}`;
}

/**
 * Envoie une requête JSON au backend et renvoie le corps décodé.
 *
 * @param chemin chemin de la route, commençant par « / » (ex. "/competences").
 * @param options méthode et corps éventuel (objet sérialisé en JSON).
 * @returns le corps JSON de la réponse, typé par l'appelant.
 * @throws ErreurApi si le serveur est injoignable (code 0) ou répond hors 2xx.
 */
export async function requete<T>(chemin: string, options: { methode?: "GET" | "POST"; corps?: unknown } = {}): Promise<T> {
  let reponse: Response;
  const jeton = jetonCourant;
  const entetes: Record<string, string> = {};
  if (options.corps !== undefined) entetes["Content-Type"] = "application/json";
  if (jeton) entetes.Authorization = `Bearer ${jeton}`;
  try {
    reponse = await fetch(`${URL_API}${chemin}`, {
      method: options.methode ?? "GET",
      headers: entetes,
      body: options.corps === undefined ? undefined : JSON.stringify(options.corps),
    });
  } catch {
    // fetch n'échoue ainsi que si la requête n'a pas abouti : serveur arrêté, mauvaise adresse ou CORS refusé.
    throw new ErreurApi(0, `API injoignable à ${URL_API} : le backend est-il lancé ?`);
  }
  const corps: unknown = reponse.status === 204 ? null : await reponse.json().catch(() => null);
  if (reponse.status === 401 && jeton && jeton === jetonCourant) surSessionPerdue?.();
  if (!reponse.ok) {
    throw new ErreurApi(reponse.status, messageErreur(corps, reponse.status));
  }
  return corps as T;
}
