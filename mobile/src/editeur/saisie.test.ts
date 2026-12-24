/** Tests de la saisie du code sur téléphone (MOBILE-2) : insertion et indentation après un retour à la ligne. */
import assert from "node:assert/strict";
import { test } from "node:test";

import { indenterApresRetour, inserer } from "./saisie.ts";

const QUATRE = "    ";

test("insertion à la place de la sélection", () => {
  assert.deepEqual(inserer("ab", 1, 1, "X"), { texte: "aXb", curseur: 2 });
  assert.deepEqual(inserer("abcd", 1, 3, QUATRE), { texte: "a    d", curseur: 5 });
  assert.deepEqual(inserer("ab", 9, 9, ")"), { texte: "ab)", curseur: 3 });
});

test("retour après « : » : un niveau de plus", () => {
  assert.deepEqual(indenterApresRetour("def f():", "def f():\n", QUATRE), { texte: "def f():\n    ", curseur: 13 });
  assert.deepEqual(indenterApresRetour("    if x:", "    if x:\n", QUATRE), { texte: "    if x:\n        ", curseur: 18 });
});

test("retour dans un bloc : même indentation, au milieu du texte aussi", () => {
  const ancien = "def f():\n    a = 1\nfin";
  const nouveau = "def f():\n    a = 1\n\nfin";
  assert.deepEqual(indenterApresRetour(ancien, nouveau, QUATRE), { texte: "def f():\n    a = 1\n    \nfin", curseur: 23 });
});

test("rien à faire : ligne sans indentation, collage, effacement, autre caractère", () => {
  assert.equal(indenterApresRetour("x = 1", "x = 1\n", QUATRE), null);
  assert.equal(indenterApresRetour("a", "a\nb", QUATRE), null);
  assert.equal(indenterApresRetour("ab", "a", QUATRE), null);
  assert.equal(indenterApresRetour("    a", "    ab", QUATRE), null);
});
