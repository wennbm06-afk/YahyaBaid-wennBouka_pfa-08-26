/**
 * Tests du client HTTP (UI-5, 22/12/2026) : jeton joint aux requêtes, session perdue sur 401, réponse vide (204),
 * erreurs lisibles. fetch est simulé : aucun appel au vrai backend.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { definirJeton, ErreurApi, reagirSessionPerdue, requete } from "./client";

function reponse(statut: number, corps: unknown = null): Response {
  return new Response(corps === null ? null : JSON.stringify(corps), { status: statut, headers: { "Content-Type": "application/json" } });
}

const fetchSimule = vi.fn<typeof fetch>();

beforeEach(() => {
  vi.stubGlobal("fetch", fetchSimule);
  fetchSimule.mockReset();
});

afterEach(() => {
  definirJeton(null);
  reagirSessionPerdue(null);
  vi.unstubAllGlobals();
});

function entetes(appel = 0): Record<string, string> {
  return (fetchSimule.mock.calls[appel][1]?.headers ?? {}) as Record<string, string>;
}

describe("requete", () => {
  it("n'envoie aucun en-tête Authorization sans session", async () => {
    fetchSimule.mockResolvedValue(reponse(200, { ok: true }));
    await requete("/sante");
    expect(entetes().Authorization).toBeUndefined();
  });

  it("joint le jeton de la session ouverte", async () => {
    fetchSimule.mockResolvedValue(reponse(200, {}));
    definirJeton("jeton-abc");
    await requete("/moi");
    expect(entetes().Authorization).toBe("Bearer jeton-abc");
    expect(fetchSimule.mock.calls[0][0]).toBe("http://api.test/moi");
  });

  it("envoie le corps en JSON", async () => {
    fetchSimule.mockResolvedValue(reponse(200, {}));
    await requete("/sessions", { methode: "POST", corps: { pseudonyme: "alice" } });
    expect(entetes()["Content-Type"]).toBe("application/json");
    expect(fetchSimule.mock.calls[0][1]?.body).toBe('{"pseudonyme":"alice"}');
  });

  it("renvoie null pour une réponse 204", async () => {
    fetchSimule.mockResolvedValue(new Response(null, { status: 204 }));
    await expect(requete("/sessions/deconnexion", { methode: "POST" })).resolves.toBeNull();
  });

  it("signale une session perdue quand l'API refuse le jeton", async () => {
    const perdue = vi.fn();
    reagirSessionPerdue(perdue);
    definirJeton("jeton-expire");
    fetchSimule.mockResolvedValue(reponse(401, { detail: "session absente ou expirée : se connecter" }));
    await expect(requete("/etat/alice")).rejects.toMatchObject({ code: 401 });
    expect(perdue).toHaveBeenCalledOnce();
  });

  it("ne signale rien pour un 401 sans session (mauvais mot de passe à la connexion)", async () => {
    const perdue = vi.fn();
    reagirSessionPerdue(perdue);
    fetchSimule.mockResolvedValue(reponse(401, { detail: "pseudonyme ou mot de passe incorrect" }));
    await expect(requete("/sessions", { methode: "POST", corps: {} })).rejects.toBeInstanceOf(ErreurApi);
    expect(perdue).not.toHaveBeenCalled();
  });

  it("transforme les erreurs de validation en message lisible", async () => {
    fetchSimule.mockResolvedValue(reponse(422, { detail: [{ loc: ["body", "pseudonyme"], msg: "trop court" }] }));
    await expect(requete("/comptes", { methode: "POST", corps: {} })).rejects.toThrow("body.pseudonyme : trop court");
  });

  it("signale un serveur injoignable (code 0)", async () => {
    fetchSimule.mockRejectedValue(new TypeError("Failed to fetch"));
    await expect(requete("/sante")).rejects.toMatchObject({ code: 0 });
  });
});
