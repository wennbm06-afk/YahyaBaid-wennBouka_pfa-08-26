/**
 * Tests de l'ancienneté lisible (ilYa, SESSIONS-1, 23/12/2026) : minutes, heures, puis date au-delà d'un jour.
 */
import { describe, expect, it } from "vitest";

import { dateHeure, ilYa } from "./format";

const MAINTENANT = Date.parse("2026-12-23T15:00:00Z");

describe("ancienneté", () => {
  it("dit « à l'instant », puis les minutes et les heures", () => {
    expect(ilYa("2026-12-23T14:59:40Z", MAINTENANT)).toBe("à l'instant");
    expect(ilYa("2026-12-23T14:55:00Z", MAINTENANT)).toBe("il y a 5 min");
    expect(ilYa("2026-12-23T12:00:00Z", MAINTENANT)).toBe("il y a 3 h");
  });

  it("donne la date au-delà d'un jour", () => {
    expect(ilYa("2026-12-21T15:00:00Z", MAINTENANT)).toBe(dateHeure("2026-12-21T15:00:00Z"));
  });
});
