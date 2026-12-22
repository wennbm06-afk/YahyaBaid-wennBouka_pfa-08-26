/**
 * Tests de « Pourquoi cet exercice ? » en mots (MOTIV-1, 22/12/2026) : chaque phrase vient d'un champ présent,
 * aucun chiffre n'apparaît.
 */
import { describe, expect, it } from "vitest";

import type { Recommandation } from "../types/api";
import { enumerer, motivation } from "./motivation";

const NOMS: Record<string, string> = { C01: "Variables", C02: "Types", C05: "Conditions" };
const nom = (id: string) => NOMS[id] ?? id;

function reco(justification: Recommandation["justification"], objectif: string | null = null): Recommandation {
  return { statut: "ok", politique: "P2", exercice_id: "EX", score: 0.5, justification, objectif, prerequis_proposes: [] };
}

describe("motivation", () => {
  it("nouvelle notion, bases solides et fragiles, niveau, sans aucun chiffre", () => {
    const m = motivation(
      reco({
        competence: "C05",
        maitrise: 0.1,
        difficulte: 1,
        difficulte_cible: 1,
        diversite: 1,
        prerequis: [
          { source: "C01", type: "obligatoire", maitrise: 0.97 },
          { source: "C02", type: "obligatoire", maitrise: 0.4 },
        ] as Recommandation["justification"]["prerequis"],
      }),
      nom,
    );
    expect(m.accroche).toContain("nouvelle notion : Conditions");
    expect(m.phrases.join(" ")).toContain("les bases qu'il faut : Variables");
    expect(m.phrases.join(" ")).toContain("Il fait aussi appel à Types");
    expect(m.phrases.join(" ")).not.toMatch(/\d/);
  });

  it("presque acquise, changement d'angle et objectif", () => {
    const m = motivation(reco({ competence: "C01", maitrise: 0.9, diversite: 0.5 }, "C05"), nom);
    expect(m.accroche).toContain("Dernière ligne droite");
    expect(m.phrases.some((p) => p.includes("change d'angle"))).toBe(true);
    expect(m.phrases.some((p) => p.includes("objectif : Conditions"))).toBe(true);
  });

  it("préfère la connaissance exacte de l'état à la valeur arrondie", () => {
    expect(motivation(reco({ competence: "C01", maitrise: 0.1 }), nom, { C01: 0.5 }).accroche).toContain("bonne voie");
  });

  it("tirage au hasard (P0) : pas de compétence, une phrase", () => {
    expect(motivation(reco({ nb_candidats: 12 }), nom)).toEqual({ accroche: null, phrases: [expect.stringContaining("au hasard")] });
  });

  it("compétence à finir (PARCOURS-1) : phrase en tête, restants en lettres", () => {
    const m = motivation(reco({ competence: "C01", maitrise: 0.5, parcours: { competence: "C01", valides: 1, total: 3 } }), nom);
    expect(m.phrases[0]).toContain("On termine d'abord Variables");
    expect(m.phrases[0]).toContain("encore deux exercices");
    expect(m.phrases.join(" ")).not.toMatch(/\d/);
  });

  it("énumère en français", () => {
    expect(enumerer(["A", "B", "C"])).toBe("A, B et C");
    expect(enumerer(["A"])).toBe("A");
  });
});
