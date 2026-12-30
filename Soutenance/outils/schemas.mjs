// Rend les schémas HTML du rapport en images PNG (usage : node schemas.mjs).
import { pathToFileURL } from "node:url";
import path from "node:path";
import { ouvrirChrome, attendre } from "./cdp.mjs";

const ICI = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Z]:)/, "$1"));
const nav = await ouvrirChrome({ largeur: 1260, hauteur: 900 });
for (const nom of ["architecture"]) {
  await nav.aller(pathToFileURL(path.join(ICI, `${nom}.html`)).href, "!!document.querySelector('#schema')");
  await attendre(400);
  await nav.capturerElement("#schema", path.join(ICI, "../figures", `${nom}.png`));
  console.log("schéma :", nom);
}
await nav.fermer();
