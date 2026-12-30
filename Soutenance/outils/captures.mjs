// Captures d'écran du démonstrateur pour le rapport et la présentation.
// Prérequis : API en mémoire sur http://127.0.0.1:8000 et interface Vite sur http://localhost:5173 (aucune base réelle).
// Usage : node captures.mjs <solutions.json>
import { readFileSync } from "node:fs";
import { randomUUID } from "node:crypto";
import path from "node:path";
import { ouvrirChrome, attendre } from "./cdp.mjs";

const API = "http://127.0.0.1:8000";
const WEB = "http://localhost:5173";
const ICI = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Z]:)/, "$1"));
const SORTIE = path.join(ICI, "../captures");
const SOLUTIONS = JSON.parse(readFileSync(process.argv[2], "utf-8"));
const PSEUDO = "lina-demo";
const MDP = "demonstration-pfa08";

async function appel(methode, route, corps, jeton) {
  const r = await fetch(API + route, { method: methode, headers: { "Content-Type": "application/json",
    ...(jeton ? { Authorization: `Bearer ${jeton}` } : {}) }, body: corps ? JSON.stringify(corps) : undefined });
  const texte = await r.text();
  if (!r.ok) throw new Error(`${methode} ${route} : ${r.status} ${texte}`);
  return texte ? JSON.parse(texte) : null;
}

// 1. Compte de démonstration et quelques exercices réussis (par l'API, comme le ferait l'interface)
let session, neuf = true;
try { session = await appel("POST", "/comptes", { pseudonyme: PSEUDO, mot_de_passe: MDP }); }
catch { session = await appel("POST", "/sessions", { pseudonyme: PSEUDO, mot_de_passe: MDP }); neuf = false; }
for (let i = 0; neuf && i < 4; i++) {
  const reco = await appel("POST", "/recommandations", { apprenant_id: PSEUDO, emission_id: randomUUID() }, session.jeton);
  const r = await appel("POST", "/interactions", { apprenant_id: PSEUDO, exercice_id: reco.exercice_id,
    code: SOLUTIONS[reco.exercice_id], requete_id: randomUUID() }, session.jeton);
  console.log("préparation :", reco.exercice_id, r.verdict);
}

await fetch(API + "/sessions/deconnexion", { method: "POST", headers: { Authorization: `Bearer ${session.jeton}` } });
const nav = await ouvrirChrome({ largeur: 1440, hauteur: 900 });
process.on("uncaughtException", async (e) => { console.error(e); await nav.fermer(); process.exit(1); });
process.on("unhandledRejection", async (e) => { console.error(e); await nav.fermer(); process.exit(1); });
const { cdp, evaluer } = nav;
await cdp("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: "light" }] });
await cdp("Emulation.setFocusEmulationEnabled", { enabled: true });
await cdp("Browser.grantPermissions", { origin: WEB, permissions: ["clipboardReadWrite", "clipboardSanitizedWrite"] });
const capture = async (nom, h) => { await nav.capturer(path.join(SORTIE, `${nom}.png`), { hauteur: h }); console.log("capture :", nom); };
const defiler = (sel, bloc = "start") => evaluer(`document.querySelector(${JSON.stringify(sel)})?.scrollIntoView({ block: "${bloc}" })`);

// Saisit un code dans l'éditeur Monaco comme au clavier : clic dans l'éditeur, puis ligne par ligne ; après chaque
// retour à la ligne, l'indentation ajoutée par l'éditeur est sélectionnée (Maj + Début) et remplacée par la bonne.
async function touche(key, code, vk, modifiers = 0, text) {
  await cdp("Input.dispatchKeyEvent", { type: text ? "keyDown" : "rawKeyDown", key, code, windowsVirtualKeyCode: vk, modifiers, ...(text ? { text } : {}) });
  await cdp("Input.dispatchKeyEvent", { type: "keyUp", key, code, windowsVirtualKeyCode: vk, modifiers });
}
async function collerCode(code) {
  const b = await evaluer(`(() => { const r = document.querySelector(".monaco-editor .view-lines").getBoundingClientRect(); return { x: r.x + 80, y: r.y + 10 }; })()`);
  for (const type of ["mousePressed", "mouseReleased"]) await cdp("Input.dispatchMouseEvent", { type, x: b.x, y: b.y, button: "left", clickCount: 1 });
  await attendre(300);
  await touche("a", "KeyA", 65, 2);
  const lignes = code.replace(/\s+$/, "").split("\n");
  for (let i = 0; i < lignes.length; i++) {
    if (i > 0) { await touche("Enter", "Enter", 13, 0, "\r"); await touche("Home", "Home", 36, 8); }
    await cdp("Input.insertText", { text: lignes[i].length ? lignes[i] : " " });
    if (!lignes[i].length) await touche("Backspace", "Backspace", 8);
  }
  await attendre(500);
  const lu = (await evaluer(`[...document.querySelectorAll(".monaco-editor .view-line")].map((l) => l.innerText.replace(/\\u00a0/g, " ")).join("\\n")`)) ?? "";
  const norm = (s) => s.split("\n").map((l) => l.replace(/\s+$/, "")).join("\n").trim();
  if (norm(lu) !== norm(code)) throw new Error("code mal saisi :\n" + lu);
}

// 2. Page publique (première visite)
await nav.aller(WEB + "/", "!!document.querySelector('.vitrine')"); await attendre(3500);
await capture("c01_vitrine", 900);

// 3. Connexion par l'interface
if (!(await nav.cliquer("J'ai déjà un compte"))) await nav.cliquer("Me connecter");
await nav.attendreQue(`!!document.querySelector("#compte-pseudonyme")`);
await nav.taper("#compte-pseudonyme", PSEUDO); await nav.taper("#compte-mot-de-passe", MDP);
await capture("c02_connexion", 900);
await evaluer(`document.querySelector(".compte__formulaire button[type=submit]").click()`);
await nav.attendreQue(`!!document.querySelector(".accueil-eleve__grille")`); await attendre(1500);
await capture("c03_accueil", 1000);

// 4. Exercice : mini-cours, puis exercice résolu
await nav.cliquer("Relever le défi"); await nav.attendreQue(`!!document.querySelector(".cours__ecran")`); await attendre(4000);
await capture("c04_mini_cours", 900);
await nav.cliquer("Passer le cours"); await nav.attendreQue(`!!document.querySelector(".monaco-editor textarea")`); await attendre(1500);
const exerciceId = await evaluer(`(document.body.innerText.match(/EX-C\\d\\d-\\d\\d/) || [])[0]`);
console.log("exercice affiché :", exerciceId);
await capture("c05_exercice", 1000);
await collerCode(SOLUTIONS[exerciceId]);
await nav.cliquer("Soumettre"); await nav.attendreQue(`!!document.querySelector(".evolution")`, 90000); await attendre(1800);
await defiler(".exercice__travail"); await attendre(500);
await capture("c06_resultat", 1000);

// 5. Exercice suivant, correction demandée et variante proposée
await nav.cliquer("Exercice suivant"); await attendre(1500);
if (await evaluer(`!!document.querySelector(".cours__ecran")`)) { await nav.cliquer("Passer le cours"); }
await nav.attendreQue(`!!document.querySelector(".monaco-editor textarea")`); await attendre(1200);
await nav.cliquer("Voir la correction"); await attendre(600);
await nav.cliquer("Oui, voir la correction"); await nav.attendreQue(`!!document.querySelector(".correction__code")`); await attendre(1200);
await defiler(".correction__code", "center"); await attendre(500);
await capture("c08_correction", 1000);

// 6. Assistant épinglé avec une réponse citée
await evaluer(`document.querySelector(".assistant__bouton").click()`); await nav.attendreQue(`!!document.querySelector(".assistant__tiroir--ouvert")`);
await nav.cliquer("Épingler"); await attendre(500);
await nav.taper(".aide__question", "Comment parcourir une liste avec une boucle for ?");
await nav.cliquer("Demander de l'aide"); await nav.attendreQue(`!!document.querySelector(".aide__citations")`, 90000); await attendre(1200);
await evaluer(`window.scrollTo(0, 0)`);
await capture("c09_assistant", 1000);

// 7. Progression (assistant fermé pour laisser toute la largeur)
await nav.cliquer("Détacher"); await attendre(300);
await evaluer(`document.querySelector('[aria-label="Fermer l\\'assistant"]')?.click()`); await attendre(300);
await nav.aller(WEB + "/progression", "!!document.querySelector('.carte-competences')"); await attendre(2500);
await capture("c10_progression", 1100);

// 8. Profil : appareils connectés et historique
await nav.aller(WEB + "/profil", "!!document.querySelector('.historique__liste')"); await attendre(1500);
await defiler(".sessions"); await attendre(400);
await capture("c11_profil", 1100);

// 9. Mode sombre sur la carte
await nav.aller(WEB + "/progression", "!!document.querySelector('.carte-competences')"); await attendre(1500);
await evaluer(`document.querySelector(".bouton-theme").click()`); await attendre(1500);
await capture("c12_sombre", 1000);
await evaluer(`document.querySelector(".bouton-theme").click()`);

await nav.fermer();
console.log("fini");
