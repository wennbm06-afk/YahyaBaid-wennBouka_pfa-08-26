/**
 * Tests de l'accueil de l'apprenant (ACCUEIL-2) : salutation selon l'heure, conseil stable sur une journée et
 * différent le lendemain.
 */
import { describe, expect, it } from "vitest";

import { conseilDuJour, salutation } from "./accueil";

describe("accueil", () => {
  it("dit bonjour le jour et bonsoir le soir", () => {
    expect(salutation("lina", 9)).toBe("Bonjour, lina");
    expect(salutation("lina", 17)).toBe("Bonjour, lina");
    expect(salutation("lina", 18)).toBe("Bonsoir, lina");
    expect(salutation("lina", 2)).toBe("Bonsoir, lina");
  });

  it("garde le même conseil toute la journée, puis en change", () => {
    const liste = ["a", "b", "c"];
    expect(conseilDuJour(new Date(2026, 11, 23, 8), liste)).toBe(conseilDuJour(new Date(2026, 11, 23, 22), liste));
    expect(conseilDuJour(new Date(2026, 11, 24, 8), liste)).not.toBe(conseilDuJour(new Date(2026, 11, 23, 8), liste));
    expect(conseilDuJour(new Date(2026, 0, 1), liste)).toBe("a");
  });
});
