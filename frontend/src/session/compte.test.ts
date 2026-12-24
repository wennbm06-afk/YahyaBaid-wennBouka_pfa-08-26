/** Tests des règles du formulaire de compte (MOBILE-1, 24/12/2026 : sorties de FormulaireCompte.tsx). */
import { describe, expect, it } from "vitest";

import { ErreurApi } from "../api/client";
import * as T from "../textes/compte";
import { controlerChangement, controlerSaisie, messageErreurChangement, messageErreurCompte } from "./compte";

describe("controlerSaisie", () => {
  const ok = { pseudonyme: " renard-42 ", motDePasse: "un-mot-solide", confirmation: "un-mot-solide" };
  it("accepte une saisie correcte dans les deux onglets", () => {
    expect(controlerSaisie("inscription", ok)).toBeNull();
    expect(controlerSaisie("connexion", { ...ok, confirmation: "" })).toBeNull();
  });
  it("refuse pseudonyme, mot de passe court, confirmation différente, mot de passe vide", () => {
    expect(controlerSaisie("connexion", { ...ok, pseudonyme: "a b" })).toBe(T.ERREUR_PSEUDONYME);
    expect(controlerSaisie("inscription", { ...ok, motDePasse: "court", confirmation: "court" })).toBe(T.ERREUR_MOT_DE_PASSE_COURT);
    expect(controlerSaisie("inscription", { ...ok, confirmation: "autre-mot-solide" })).toBe(T.ERREUR_CONFIRMATION);
    expect(controlerSaisie("connexion", { ...ok, motDePasse: "" })).toBe(T.ERREUR_IDENTIFIANTS);
  });
});

describe("messageErreurCompte", () => {
  it("traduit les codes de l'API des comptes", () => {
    expect(messageErreurCompte(new ErreurApi(409, "x"), "inscription")).toBe(T.ERREUR_PSEUDONYME_PRIS);
    expect(messageErreurCompte(new ErreurApi(401, "x"), "connexion")).toBe(T.ERREUR_IDENTIFIANTS);
    expect(messageErreurCompte(new ErreurApi(429, "x"), "connexion")).toBe(T.ERREUR_TROP_DE_TENTATIVES);
    expect(messageErreurCompte(new ErreurApi(422, "détail"), "inscription")).toBe("détail");
    expect(messageErreurCompte(new Error("réseau"), "connexion")).toBe("réseau");
  });
});

describe("changement de mot de passe", () => {
  it("vérifie longueur et confirmation, traduit le 401", () => {
    expect(controlerChangement("un-mot-solide", "un-mot-solide")).toBeNull();
    expect(controlerChangement("court", "court")).toBe(T.ERREUR_MOT_DE_PASSE_COURT);
    expect(controlerChangement("un-mot-solide", "autre-mot-solide")).toBe(T.ERREUR_CONFIRMATION);
    expect(messageErreurChangement(new ErreurApi(401, "x"))).toBe(T.ERREUR_ANCIEN);
    expect(messageErreurChangement(new ErreurApi(422, "détail"))).toBe("détail");
  });
});
