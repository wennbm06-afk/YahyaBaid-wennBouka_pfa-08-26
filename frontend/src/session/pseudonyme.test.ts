/**
 * Tests de la règle de forme du pseudonyme (UI-5, 22/12/2026) : la même que comptes.motif_pseudonyme du backend
 * (backend/configs/demonstrateur.yaml), qui seule fait foi.
 */
import { describe, expect, it } from "vitest";

import { pseudonymeValide } from "./pseudonyme";

describe("pseudonymeValide", () => {
  it.each(["alice", "renard-42", "Bob_Leponge", "abc", "a".repeat(32)])("accepte %s", (p) => {
    expect(pseudonymeValide(p)).toBe(true);
  });

  it.each(["ab", "a".repeat(33), "élève", "nom avec espace", "alice@exemple.fr", ""])("refuse « %s »", (p) => {
    expect(pseudonymeValide(p)).toBe(false);
  });
});
