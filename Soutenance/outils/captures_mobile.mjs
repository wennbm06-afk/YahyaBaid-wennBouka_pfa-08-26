// Captures de l'application mobile (code de mobile/, rendu web d'Expo) au format d'un téléphone (390 × 844 points).
// Prérequis : API en mémoire sur http://127.0.0.1:8000 ; « npx expo start --web --port 5173 » dans mobile/
// avec EXPO_PUBLIC_URL_API=http://127.0.0.1:8000. Usage : node captures_mobile.mjs <solutions.json> [pseudonyme]
import { readFileSync, mkdirSync } from "node:fs";
import path from "node:path";
import { ouvrirChrome, attendre } from "./cdp.mjs";

const ICI = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Z]:)/, "$1"));
const SORTIE = path.join(ICI, "../captures");
mkdirSync(SORTIE, { recursive: true });
const SOLUTIONS = JSON.parse(readFileSync(process.argv[2], "utf-8"));
const PSEUDO = process.argv[3] || "lina-mobile";
const MDP = "demonstration-pfa08";
// « fin » : second passage sans l'assistant, seules les captures m06 à m08 sont écrites.
const FIN = process.argv[4] === "fin";

const nav = await ouvrirChrome({ largeur: 390, hauteur: 844 });
const echec = async (e) => { console.error(e); await nav.fermer(); process.exit(1); };
process.on("uncaughtException", echec); process.on("unhandledRejection", echec);
const { cdp, evaluer } = nav;
await cdp("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
await cdp("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: "light" }] });
await cdp("Emulation.setFocusEmulationEnabled", { enabled: true });
nav.on("Runtime.exceptionThrown", (p) => console.log("exception :", p.exceptionDetails?.exception?.description?.slice(0, 200)));
const capture = async (nom) => { if (FIN && nom < "m06") return; await attendre(700); await nav.capturer(path.join(SORTIE, `${nom}.png`)); console.log("capture :", nom); };

// Élément visible le plus petit dont le texte commence par « texte » ; touché par de vrais événements de pointeur.
const boite = (texte, exact = false) => evaluer(`(() => {
  const t = ${JSON.stringify(texte)}, ok = (s) => ${exact} ? s === t : s.startsWith(t);
  const cands = [...document.querySelectorAll("body *")].filter((e) => { const r = e.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && ok((e.innerText || e.getAttribute("aria-label") || "").trim()); });
  if (!cands.length) return null;
  const e = cands.reduce((a, b) => (a.getBoundingClientRect().width * a.getBoundingClientRect().height <= b.getBoundingClientRect().width * b.getBoundingClientRect().height ? a : b));
  e.scrollIntoView({ block: "center" }); const r = e.getBoundingClientRect();
  return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; })()`);
async function toucher(texte, { exact = false, max = 30000 } = {}) {
  let b = null;
  for (let t = 0; t < max && !(b = await boite(texte, exact)); t += 300) await attendre(300);
  if (!b) throw new Error("introuvable : " + texte);
  await attendre(250); b = await boite(texte, exact);
  for (const type of ["mouseMoved", "mousePressed", "mouseReleased"])
    await cdp("Input.dispatchMouseEvent", { type, x: b.x, y: b.y, button: type === "mouseMoved" ? "none" : "left", clickCount: 1 });
  await attendre(500);
}
const present = (texte) => evaluer(`document.body.innerText.includes(${JSON.stringify(texte)})`);
async function attendreTexte(texte, max = 60000) {
  for (let t = 0; t < max; t += 300) { if (await present(texte)) return; await attendre(300); }
  throw new Error("texte absent : " + texte);
}
async function saisir(selecteur, texte, index = 0) {
  await evaluer(`document.querySelectorAll(${JSON.stringify(selecteur)})[${index}].focus()`);
  await cdp("Input.insertText", { text: texte }); await attendre(200);
}

// 1. Création du compte
await nav.aller("http://localhost:5173/"); await attendreTexte("Créer mon compte", 180000); await attendre(1000);
await saisir("input", PSEUDO, 0); await saisir("input", MDP, 1); await saisir("input", MDP, 2);
await evaluer(`document.activeElement.blur(); window.scrollTo(0, 0)`);
await capture("m01_inscription");
await toucher("Créer mon compte", { exact: true });
await attendreTexte("Bienvenue"); await attendre(2500);
await capture("m02_accueil");

// 2. Exercice : mini-cours éventuel, puis code saisi et soumis
await toucher("Exercice", { exact: true }); await attendre(3000);
for (let k = 0; k < 40 && !(await evaluer(`!!document.querySelector("textarea")`)); k++) {
  if (await present("Passer le cours")) await toucher("Passer le cours").catch(() => {});
  else if (await present("Commencer l'exercice")) await toucher("Commencer l'exercice").catch(() => {});
  else if (await present("Relever le défi")) await toucher("Relever le défi").catch(() => {});
  await attendre(1000);
}
const ex = await evaluer(`(document.body.innerText.match(/EX-C\\d\\d-\\d\\d/) || [])[0]`); console.log("exercice :", ex);
await evaluer(`(() => { const z = document.querySelector("textarea"); z.focus(); z.select(); })()`);
for (const [i, ligne] of SOLUTIONS[ex].replace(/\s+$/, "").split("\n").entries()) {
  await cdp("Input.insertText", { text: (i ? "\n" : "") + ligne.trimStart() }); await attendre(150);
}
await attendre(600);
await evaluer(`document.querySelector("textarea").scrollIntoView({ block: "center" })`);
await capture("m03_exercice");
await toucher("Soumettre", { exact: true });
await attendreTexte("Réussi", 90000); await attendre(1200);
await evaluer(`[...document.querySelectorAll("body *")].find((e) => (e.innerText || "").trim().startsWith("Réussi"))?.scrollIntoView({ block: "center" })`);
await capture("m04_resultat");

// 3. Assistant épinglé en bas de l'écran
if (!FIN) {
await toucher("Assistant", { exact: true }); await attendre(1200);
await toucher("Épingler").catch(async () => { await toucher("Épingler l'assistant"); });
await attendre(800);
const champ = await evaluer(`(() => { const t = [...document.querySelectorAll("textarea, input")].filter((e) => e.getBoundingClientRect().height > 0); return t.length - 1; })()`);
await saisir("textarea, input", "Comment parcourir une liste avec une boucle for ?", champ);
await toucher("Demander de l'aide");
await attendreTexte("Techniques de boucles", 90000).catch(() => attendreTexte("Sources", 30000)); await attendre(1500);
await capture("m05_assistant_epingle");

// 4. Progression, profil, thème sombre (assistant refermé)
await toucher("Fermer l'assistant").catch(() => {}); await attendre(800);
}
await toucher("Progression", { exact: true }); await attendreTexte("Votre carte", 30000).catch(() => {}); await attendre(2000);
await capture("m06_progression");
await toucher("Profil", { exact: true }); await attendre(2500);
await capture("m07_profil");
await toucher("Progression", { exact: true }); await attendre(1500);
await toucher("☾", { exact: true }).catch(() => evaluer(`document.querySelector('[aria-label*="thème"]')?.click()`)); await attendre(1500);
await capture("m08_sombre");

await nav.fermer();
console.log("fini");
