/**
 * Client HTTP de l'application mobile (MOBILE-1, 24/12/2026) : remplace frontend/src/api/client.ts partout (Metro,
 * metro.config.js), avec le MÊME contrat (requete, definirJeton, reagirSessionPerdue, ErreurApi) ; ainsi les appels
 * de l'API du web (frontend/src/api/tuteur.ts, comptes.ts), qui nomment les routes, sont repris sans copie.
 * Différences : adresse lue par mobile/src/config.ts, en-tête User-Agent de l'application (« Appareils connectés »),
 * message d'erreur qui rappelle que le téléphone doit voir le poste sur le Wi-Fi. Le mot de passe ne fait que passer.
 */
import Constants from "expo-constants";
import { Platform } from "react-native";

import { URL_API } from "../config";
import { enTeteAppareil } from "./enTete";

const EN_TETE_APPAREIL = enTeteAppareil(Constants.expoConfig?.version ?? "0", Platform.OS, Platform.OS === "ios" && Platform.isPad);

/** Jeton de la session ouverte (posé par src/session/session.tsx), ou null. */
let jetonCourant: string | null = null;
/** Appelé quand l'API refuse le jeton joint (401) : l'application ferme alors la session. */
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

/** Message lisible d'une erreur FastAPI : detail est une chaîne, ou une liste d'erreurs de validation (422). */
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
 * @throws ErreurApi si le serveur est injoignable (code 0) ou répond hors 2xx.
 */
export async function requete<T>(chemin: string, options: { methode?: "GET" | "POST"; corps?: unknown } = {}): Promise<T> {
  if (!URL_API) throw new ErreurApi(0, "Adresse de l'API absente : renseigner EXPO_PUBLIC_URL_API (voir mobile/.env.example).");
  const jeton = jetonCourant;
  const entetes: Record<string, string> = { "User-Agent": EN_TETE_APPAREIL };
  if (options.corps !== undefined) entetes["Content-Type"] = "application/json";
  if (jeton) entetes.Authorization = `Bearer ${jeton}`;
  let reponse: Response;
  try {
    reponse = await fetch(`${URL_API}${chemin}`, {
      method: options.methode ?? "GET",
      headers: entetes,
      body: options.corps === undefined ? undefined : JSON.stringify(options.corps),
    });
  } catch {
    throw new ErreurApi(0, `API injoignable à ${URL_API} : le backend est-il lancé, et le téléphone sur le même Wi-Fi que le poste ?`);
  }
  const corps: unknown = reponse.status === 204 ? null : await reponse.json().catch(() => null);
  if (reponse.status === 401 && jeton && jeton === jetonCourant) surSessionPerdue?.();
  if (!reponse.ok) throw new ErreurApi(reponse.status, messageErreur(corps, reponse.status));
  return corps as T;
}
