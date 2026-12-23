/**
 * Tests de la première visite (ACCUEIL-1, 23/12/2026) : onglet de l'accueil selon ce que le navigateur a vu,
 * bienvenue à voir après une inscription seulement, une seule fois, et rangée par pseudonyme.
 */
import { describe, expect, it } from "vitest";

import {
  bienvenueAVoir,
  bienvenueVue,
  CHEMIN_BIENVENUE,
  CHEMIN_EXERCICE,
  destinationApresConnexion,
  modeAccueilParDefaut,
  noterSession,
  type StockageBienvenue,
} from "./bienvenue";

function fauxStockage(): StockageBienvenue {
  const valeurs = new Map<string, string>();
  return {
    getItem: (c) => valeurs.get(c) ?? null,
    setItem: (c, v) => void valeurs.set(c, v),
    removeItem: (c) => void valeurs.delete(c),
  };
}

describe("première visite", () => {
  it("ouvre l'accueil sur « Créer un compte » tant qu'aucune session n'a été ouverte ici", () => {
    const stockage = fauxStockage();
    expect(modeAccueilParDefaut(stockage)).toBe("inscription");
    noterSession(stockage, "lina", false);
    expect(modeAccueilParDefaut(stockage)).toBe("connexion");
  });

  it("après une inscription, conduit une seule fois à la bienvenue, puis à l'exercice", () => {
    const stockage = fauxStockage();
    noterSession(stockage, "lina", true);
    expect(destinationApresConnexion(stockage, "lina")).toBe(CHEMIN_BIENVENUE);
    bienvenueVue(stockage, "lina");
    expect(destinationApresConnexion(stockage, "lina")).toBe(CHEMIN_EXERCICE);
  });

  it("après une simple connexion, conduit à l'exercice", () => {
    const stockage = fauxStockage();
    noterSession(stockage, "lina", false);
    expect(bienvenueAVoir(stockage, "lina")).toBe(false);
    expect(destinationApresConnexion(stockage, "lina")).toBe(CHEMIN_EXERCICE);
  });

  it("range la bienvenue par pseudonyme", () => {
    const stockage = fauxStockage();
    noterSession(stockage, "lina", true);
    expect(bienvenueAVoir(stockage, "lina")).toBe(true);
    expect(bienvenueAVoir(stockage, "sami")).toBe(false);
  });
});
