// Rend le logo du tuteur (frontend/public/favicon.svg) en PNG transparent de 600 × 600 px pour la page de garde.
// Usage : node logo_tuteur.mjs <favicon.svg> <sortie.png>
import { readFileSync } from "node:fs";
import { ouvrirChrome, attendre } from "./cdp.mjs";
const svg = readFileSync(process.argv[2], "utf-8").replace(/<!--[\s\S]*?-->/g, "");
const nav = await ouvrirChrome({ largeur: 600, hauteur: 600 });
await nav.cdp("Emulation.setDefaultBackgroundColorOverride", { color: { r: 0, g: 0, b: 0, a: 0 } });
await nav.aller("data:text/html;base64," + Buffer.from(`<html><body style="margin:0;background:transparent">
  ${svg.replace("<svg ", '<svg width="600" height="600" ')}</body></html>`).toString("base64"));
await attendre(800);
await nav.capturer(process.argv[3]);
await nav.fermer();
