/** Tests de la lecture de la carte (MOBILE-3) : règles partagées par le web et l'application mobile. */
import { describe, expect, it } from "vitest";

import { cheminArc, compteurCompetence, etatCompetence, estIncomplete, etiquetteCarte } from "./lecture";

const maitrise = { C1: 0.9, C2: 0.4 };
const avancement = { C1: { valides: 5, total: 5 }, C2: { valides: 2, total: 5 } };

describe("lecture de la carte", () => {
  it("état d'un nœud", () => {
    expect(etatCompetence("C1", maitrise, ["C1"])).toBe("maitrisee");
    expect(etatCompetence("C2", maitrise, ["C1"])).toBe("en-cours");
    expect(etatCompetence("C3", maitrise, ["C1"])).toBe("a-priori");
  });
  it("incomplète : quittée avant la fin, ni défi ni objectif", () => {
    expect(estIncomplete("C2", maitrise, avancement, null, null)).toBe(true);
    expect(estIncomplete("C2", maitrise, avancement, "C2", null)).toBe(false);
    expect(estIncomplete("C2", maitrise, avancement, null, "C2")).toBe(false);
    expect(estIncomplete("C1", maitrise, avancement, null, null)).toBe(false);
  });
  it("compteur, étiquette et arc", () => {
    expect(compteurCompetence("C2", maitrise, avancement)).toBe("2/5");
    expect(compteurCompetence("C3", maitrise, avancement)).toBeNull();
    expect(etiquetteCarte("Compréhensions de listes", 16)).toBe("Compréhensions…");
    expect(etiquetteCarte("Boucles", 16)).toBe("Boucles");
    expect(cheminArc({ x: 0, y: 0 }, { x: 100, y: 50 }, 10)).toBe("M 10 0 C 50 0, 50 50, 90 50");
  });
});
