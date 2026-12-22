/**
 * Tests de l'animation des mini-cours (COURS-1, 22/12/2026) : découpage de l'exemple, durées, vue à un instant.
 */
import { describe, expect, it } from "vitest";

import { avancement, decouperCode, dureeEtape, numeroSection, vueAuTemps } from "./animation";

const R = { caractere: 10, sortie: 100, mot: 50, pause: 200, minimum: 1000 };

describe("decouperCode", () => {
  it("distingue saisie et sortie dans une console", () => {
    expect(decouperCode(">>> 2 + 2\n4\n...     print(a)\n")).toEqual([
      { texte: ">>> 2 + 2", saisie: true },
      { texte: "4", saisie: false },
      { texte: "...     print(a)", saisie: true },
    ]);
  });

  it("saisit tout un exemple sans invite", () => {
    expect(decouperCode("def f(x):\n    return x").every((l) => l.saisie)).toBe(true);
  });

  it("une invite seule (« >>> ») est une saisie", () => {
    expect(decouperCode(">>> a\n>>>\n1")[1].saisie).toBe(true);
  });

  it("aucun code : aucune ligne", () => {
    expect(decouperCode(null)).toEqual([]);
  });
});

describe("vueAuTemps", () => {
  const lignes = decouperCode(">>> ab\n7");      // 6 caractères (60 ms) puis une sortie (100 ms)

  it("écrit la saisie caractère par caractère", () => {
    expect(vueAuTemps(lignes, 25, R)).toEqual({ lignes: [{ texte: ">>", saisie: true }], enFrappe: true });
  });

  it("n'affiche la sortie qu'une fois son temps écoulé", () => {
    expect(vueAuTemps(lignes, 100, R).lignes).toHaveLength(1);
    expect(vueAuTemps(lignes, 160, R)).toEqual({ lignes, enFrappe: false });
  });
});

describe("durées et avancement", () => {
  it("prend le plus long de la frappe et de la lecture, avec la pause et le minimum", () => {
    const etape = { passage_id: "a#1", titre_section: "T", texte: "un deux", code: ">>> ab\n7" };
    expect(dureeEtape(etape, R)).toBe(1000);                                    // 160 + 200 < minimum
    expect(dureeEtape({ ...etape, texte: "mot ".repeat(30) }, { ...R, minimum: 0 })).toBe(30 * 50 + 200);
  });

  it("calcule la fraction écoulée du cours", () => {
    expect(avancement([100, 300], 1, 100)).toBe(0.5);
    expect(avancement([100, 300], 1, 999)).toBe(1);
    expect(avancement([], 0, 0)).toBe(0);
  });

  it("lit le numéro de section", () => {
    expect(numeroSection("introduction#3.1.1")).toBe("3.1.1");
  });
});
