/** Tests des identifiants aléatoires (MOBILE-2) : forme d'un UUID version 4, sans répétition. */
import assert from "node:assert/strict";
import { test } from "node:test";

import { identifiantAleatoire } from "./identifiant.ts";

const UUID_V4 = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;

test("UUID version 4 sans crypto.randomUUID", () => {
  assert.match(identifiantAleatoire(() => 0), UUID_V4);
  assert.match(identifiantAleatoire(() => 0.999), UUID_V4);
  assert.equal(identifiantAleatoire(() => 0), "00000000-0000-4000-8000-000000000000");
});

test("pas de répétition sur 1000 tirages", () => {
  const vus = new Set(Array.from({ length: 1000 }, () => identifiantAleatoire(Math.random)));
  assert.equal(vus.size, 1000);
  assert.match(identifiantAleatoire(), UUID_V4);
});
