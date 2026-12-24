/** Tests de l'en-tête de l'application (MOBILE-1) ; mêmes formes que backend/tests/test_sessions_comptes.py. */
import assert from "node:assert/strict";
import { test } from "node:test";

import { enTeteAppareil } from "./enTete.ts";

test("en-tête reconnu par le backend", () => {
  assert.equal(enTeteAppareil("1.0.0", "android", false), "PFA08Mobile/1.0.0 (Android)");
  assert.equal(enTeteAppareil("1.0.0", "ios", false), "PFA08Mobile/1.0.0 (iPhone)");
  assert.equal(enTeteAppareil("1.0.0", "ios", true), "PFA08Mobile/1.0.0 (iPad)");
  assert.equal(enTeteAppareil("1.0.0", "web", false), "PFA08Mobile/1.0.0 (inconnu)");
});
