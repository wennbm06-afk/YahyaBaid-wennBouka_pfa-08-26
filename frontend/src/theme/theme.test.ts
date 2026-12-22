/**
 * Tests du thème clair ou sombre (THEME-1) : choix enregistré prioritaire, préférence du système sinon, valeur
 * inconnue ignorée, bascule, enregistrement et pose sur <html>.
 */
import { describe, expect, it } from "vitest";

import { CLE_STOCKAGE_THEME } from "../config";
import { appliquerTheme, themeCourant, themeInitial, themeOppose, type RacineTheme, type StockageTheme } from "./theme";

function fauxStockage(valeur: string | null = null): StockageTheme & { valeurs: Map<string, string> } {
  const valeurs = new Map<string, string>();
  if (valeur !== null) valeurs.set(CLE_STOCKAGE_THEME, valeur);
  return { valeurs, getItem: (c) => valeurs.get(c) ?? null, setItem: (c, v) => void valeurs.set(c, v) };
}

describe("thème", () => {
  it("garde le choix enregistré, quelle que soit la préférence du système", () => {
    expect(themeInitial(fauxStockage("sombre"), false)).toBe("sombre");
    expect(themeInitial(fauxStockage("clair"), true)).toBe("clair");
  });

  it("suit le système sans choix enregistré ou avec une valeur inconnue", () => {
    expect(themeInitial(fauxStockage(), true)).toBe("sombre");
    expect(themeInitial(fauxStockage("bleu"), false)).toBe("clair");
    expect(themeInitial(null, false)).toBe("clair");
  });

  it("bascule et enregistre le choix sur la page", () => {
    const stockage = fauxStockage();
    const racine: RacineTheme = { dataset: {}, style: { colorScheme: "" } };
    appliquerTheme(themeOppose("clair"), stockage, racine);
    expect(themeCourant(racine)).toBe("sombre");
    expect(racine.style.colorScheme).toBe("dark");
    expect(stockage.valeurs.get(CLE_STOCKAGE_THEME)).toBe("sombre");
    appliquerTheme(themeOppose(themeCourant(racine)), stockage, racine);
    expect(themeCourant(racine)).toBe("clair");
    expect(stockage.valeurs.get(CLE_STOCKAGE_THEME)).toBe("clair");
  });
});
