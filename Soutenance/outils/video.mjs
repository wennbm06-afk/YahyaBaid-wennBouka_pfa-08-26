// Vidéo de démonstration (muette, légendée) du démonstrateur web, enregistrée par le protocole DevTools.
// Prérequis : API en mémoire sur http://127.0.0.1:8000 et interface Vite sur http://localhost:5173 (aucune base réelle).
// Usage : node video.mjs <solutions.json> <dossier_images>
import { readFileSync, writeFileSync, mkdirSync, rmSync } from "node:fs";
import path from "node:path";
import { ouvrirChrome, attendre } from "./cdp.mjs";

const WEB = "http://localhost:5173";
const SOLUTIONS = JSON.parse(readFileSync(process.argv[2], "utf-8"));
const IMAGES = process.argv[3];
rmSync(IMAGES, { recursive: true, force: true }); mkdirSync(IMAGES, { recursive: true });
const PSEUDO = process.argv[4] || "sami-demo";
const MDP = "demonstration-pfa08";

const nav = await ouvrirChrome({ largeur: 1280, hauteur: 800 });
const echec = async (e) => { console.error(e); await nav.fermer(); process.exit(1); };
process.on("uncaughtException", echec); process.on("unhandledRejection", echec);
const { cdp, evaluer } = nav;
await cdp("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: "light" }] });
await cdp("Emulation.setFocusEmulationEnabled", { enabled: true });

// Enregistrement : chaque image reçue est gardée avec son horodatage
const images = [];
nav.on("Page.screencastFrame", (p) => {
  const f = path.join(IMAGES, `i${String(images.length).padStart(5, "0")}.jpg`);
  writeFileSync(f, Buffer.from(p.data, "base64")); images.push({ f, t: p.metadata.timestamp });
  cdp("Page.screencastFrameAck", { sessionId: p.sessionId });
});

// Légende incrustée en bas de l'écran (vidéo sans son)
const legende = (texte) => evaluer(`(() => { let d = document.getElementById("pfa08-legende");
  if (!d) { d = document.createElement("div"); d.id = "pfa08-legende"; document.body.appendChild(d);
    Object.assign(d.style, { position: "fixed", left: "50%", bottom: "22px", transform: "translateX(-50%)", zIndex: 2147483647,
      background: "rgba(18,56,36,.92)", color: "#fff", font: "600 19px Calibri, Segoe UI, sans-serif", padding: "10px 22px",
      borderRadius: "10px", maxWidth: "80%", textAlign: "center", pointerEvents: "none", boxShadow: "0 4px 14px rgba(0,0,0,.25)" }); }
  d.textContent = ${JSON.stringify(texte)}; d.style.display = ${JSON.stringify(texte)} ? "block" : "none"; })()`);
const defiler = (y, duree = 1200) => evaluer(`new Promise((ok) => { const y0 = window.scrollY, y1 = ${y}, t0 = performance.now();
  const pas = (t) => { const k = Math.min(1, (t - t0) / ${duree}); window.scrollTo(0, y0 + (y1 - y0) * (1 - Math.cos(Math.PI * k)) / 2);
    k < 1 ? requestAnimationFrame(pas) : ok(); }; requestAnimationFrame(pas); })`);
const defilerVers = (sel, bloc = "start") => evaluer(`document.querySelector(${JSON.stringify(sel)})?.scrollIntoView({ behavior: "smooth", block: "${bloc}" })`);
async function taperLent(selecteur, texte, pause = 70) {
  await evaluer(`document.querySelector(${JSON.stringify(selecteur)}).focus()`);
  for (const c of texte) { await cdp("Input.insertText", { text: c }); await attendre(pause); }
}
async function touche(key, code, vk, modifiers = 0, text) {
  await cdp("Input.dispatchKeyEvent", { type: text ? "keyDown" : "rawKeyDown", key, code, windowsVirtualKeyCode: vk, modifiers, ...(text ? { text } : {}) });
  await cdp("Input.dispatchKeyEvent", { type: "keyUp", key, code, windowsVirtualKeyCode: vk, modifiers });
}
// Saisie dans Monaco caractère par caractère (voir captures.mjs pour le traitement de l'indentation automatique)
async function saisirCode(code, pause = 35) {
  const b = await evaluer(`(() => { const r = document.querySelector(".monaco-editor .view-lines").getBoundingClientRect(); return { x: r.x + 80, y: r.y + 10 }; })()`);
  for (const type of ["mousePressed", "mouseReleased"]) await cdp("Input.dispatchMouseEvent", { type, x: b.x, y: b.y, button: "left", clickCount: 1 });
  await attendre(300); await touche("a", "KeyA", 65, 2); await touche("Delete", "Delete", 46);
  const lignes = code.replace(/\s+$/, "").split("\n");
  for (let i = 0; i < lignes.length; i++) {
    if (i > 0) { await touche("Enter", "Enter", 13, 0, "\r"); await touche("Home", "Home", 36, 8); }
    if (!lignes[i].length) { await cdp("Input.insertText", { text: " " }); await touche("Backspace", "Backspace", 8); continue; }
    const indent = lignes[i].match(/^\s*/)[0];
    if (indent) await cdp("Input.insertText", { text: indent });
    for (const c of lignes[i].slice(indent.length)) { await cdp("Input.insertText", { text: c }); await attendre(pause); }
  }
  await attendre(600);
}
const exerciceAffiche = () => evaluer(`(document.body.innerText.match(/EX-C\\d\\d-\\d\\d/) || [])[0]`);
async function passerCoursSiPresent(legendeCours) {
  await nav.attendreQue(`!!document.querySelector(".cours__ecran, .monaco-editor textarea")`); await attendre(800);
  if (await evaluer(`!!document.querySelector(".cours__ecran")`)) {
    if (legendeCours) { await legende(legendeCours); await attendre(4500); await defiler(400, 2000); await attendre(2000); await defiler(0, 1000); }
  }
  for (let k = 0; k < 20 && !(await evaluer(`!!document.querySelector(".monaco-editor textarea")`)); k++) {
    if (await evaluer(`!!document.querySelector(".cours__ecran")`)) { if (!(await nav.cliquer("Passer le cours"))) await nav.cliquer("Commencer l'exercice"); }
    await attendre(1000);
  }
  if (!(await evaluer(`!!document.querySelector(".monaco-editor textarea")`)))
    throw new Error("éditeur absent ; boutons : " + (await evaluer(`[...document.querySelectorAll("button")].map((b) => b.textContent.trim()).join(" | ")`)));
  await attendre(1500);
}

// 1. Page publique (l'enregistrement commence une fois la page chargée)
await nav.aller(WEB + "/", "!!document.querySelector('.vitrine')"); await attendre(3000);
await cdp("Page.startScreencast", { format: "jpeg", quality: 88, maxWidth: 1280, maxHeight: 800, everyNthFrame: 1 });
await attendre(1500);
await legende("Tuteur pédagogique intelligent pour l'apprentissage de Python · PFA 08 · EMSI"); await attendre(4000);
await legende("La page d'accueil publique présente le tuteur avant toute inscription");
await defiler(700, 2500); await attendre(1500); await defiler(1500, 2500); await attendre(1500); await defiler(0, 2000); await attendre(800);

// 2. Création d'un compte
if (!(await evaluer(`!!document.querySelector("#compte-confirmation")`))) {
  if (!(await nav.cliquer("Créer"))) await nav.cliquer("Commencer");
}
await nav.attendreQue(`!!document.querySelector("#compte-confirmation")`);
await defilerVers(".compte__formulaire", "center"); await attendre(800);
await legende("Création d'un compte : un pseudonyme et un mot de passe, aucune donnée personnelle");
await taperLent("#compte-pseudonyme", PSEUDO);
await taperLent("#compte-mot-de-passe", MDP, 40); await taperLent("#compte-confirmation", MDP, 40); await attendre(800);
await evaluer(`document.querySelector(".compte__formulaire button[type=submit]").click()`);
await nav.attendreQue(`!!document.querySelector(".accueil-eleve__grille")`); await attendre(1200);
await legende("Après la connexion, l'accueil propose le prochain défi et le parcours"); await attendre(4500);

// 3. Mini-cours puis exercice réussi
await nav.cliquer("Relever le défi");
await passerCoursSiPresent("Chaque nouvelle compétence commence par un mini-cours de quelques écrans");
let ex = await exerciceAffiche(); console.log("exercice 1 :", ex);
await legende("L'exercice choisi par le tuteur, avec la raison de ce choix"); await attendre(4000);
await legende("L'apprenant écrit sa solution dans l'éditeur");
await saisirCode(SOLUTIONS[ex]);
await legende("Le code est exécuté côté serveur dans un processus isolé, puis comparé aux tests");
await nav.cliquer("Soumettre"); await nav.attendreQue(`!!document.querySelector(".evolution")`, 90000); await attendre(1000);
await defilerVers(".evolution", "center"); await attendre(1200);
await legende("Verdict, et estimation BKT de la compétence avant et après la réponse"); await attendre(5500);

// 4. Une erreur, puis la correction
await nav.cliquer("Exercice suivant"); await passerCoursSiPresent("");
ex = await exerciceAffiche(); console.log("exercice 2 :", ex);
// Réponse fausse : le dernier « return » neutralisé, sinon la dernière ligne retirée
const lignesSol = SOLUTIONS[ex].replace(/\s+$/, "").split("\n");
const faux = /return .+/.test(SOLUTIONS[ex]) ? SOLUTIONS[ex].replace(/return .+/, "return None")
  : lignesSol.length > 1 ? lignesSol.slice(0, -1).join("\n") : SOLUTIONS[ex];
if (faux !== SOLUTIONS[ex]) {
  await legende("Une réponse fausse cette fois…");
  await saisirCode(faux);
  await nav.cliquer("Soumettre"); await attendre(1500);
  await nav.attendreQue(`!document.querySelector(".exercice__travail button[disabled]")`, 90000).catch(() => {}); await attendre(1500);
  await evaluer(`[...document.querySelectorAll("section, div")].filter((e) => /^\\s*Pas encore/.test(e.innerText || "")).pop()?.scrollIntoView({ behavior: "smooth", block: "center" })`);
  await legende("« Pas encore » : l’estimation BKT baisse, et la solution n’est pas donnée"); await attendre(5500);
}
await evaluer(`window.scrollTo({ top: 0, behavior: "smooth" })`); await attendre(800);
await nav.cliquer("Voir la correction"); await attendre(1000);
await legende("La correction n'est montrée qu'après confirmation"); await attendre(2500);
await nav.cliquer("Oui, voir la correction"); await nav.attendreQue(`!!document.querySelector(".correction__code")`); await attendre(800);
await defilerVers(".correction__code", "center"); await attendre(1200);
await legende("Correction commentée, puis une variante pour s'exercer à nouveau"); await attendre(5000);

// 5. Assistant épinglé
await evaluer(`window.scrollTo({ top: 0, behavior: "smooth" })`); await attendre(600);
await evaluer(`document.querySelector(".assistant__bouton").click()`); await nav.attendreQue(`!!document.querySelector(".assistant__tiroir--ouvert")`);
await legende("L'assistant répond à partir du tutoriel officiel de Python"); await attendre(1500);
await nav.cliquer("Épingler"); await attendre(800);
await taperLent(".aide__question", "Comment parcourir une liste avec une boucle for ?", 45); await attendre(600);
await nav.cliquer("Demander de l'aide"); await nav.attendreQue(`!!document.querySelector(".aide__citations")`, 90000); await attendre(1000);
await legende("Chaque réponse cite les passages du tutoriel dont elle est tirée"); await attendre(3000);
await evaluer(`document.querySelector(".aide__citations")?.scrollIntoView({ behavior: "smooth", block: "center" })`); await attendre(4000);
await nav.cliquer("Détacher"); await attendre(300);
await evaluer(`document.querySelector('[aria-label="Fermer l\\'assistant"]')?.click()`); await attendre(500);

// 6. Progression, profil, thème sombre
await nav.cliquer("Progression", "a, button"); await nav.attendreQue("!!document.querySelector('.carte-competences')"); await attendre(1500);
await legende("La carte des compétences : estimation de chaque compétence et prérequis"); await attendre(3000);
await defilerVers(".carte-competences", "center"); await attendre(4500);
await nav.cliquer("Profil", "a, button"); await nav.attendreQue("!!document.querySelector('.historique__liste')"); await attendre(1200);
await legende("Le profil : appareils connectés et historique des réponses"); await attendre(2000);
await defilerVers(".sessions"); await attendre(3500);
await nav.cliquer("Progression", "a, button"); await nav.attendreQue("!!document.querySelector('.carte-competences')"); await attendre(1000);
await evaluer(`document.querySelector(".bouton-theme").click()`); await attendre(800);
await legende("Thème sombre, gardé d'une visite à l'autre"); await attendre(4000);
await evaluer(`document.querySelector(".bouton-theme").click()`); await attendre(800);
await legende("Fin de la démonstration · BAID Yahya · BOUKA Wenn · EMSI 2026–2027"); await attendre(3500);

await cdp("Page.stopScreencast"); await attendre(500);
// Liste pour ffmpeg (démultiplexeur concat) : durée de chaque image = écart avec la suivante
const lignes = images.map((im, i) => `file '${im.f.replace(/\\/g, "/")}'\nduration ${(i + 1 < images.length ? images[i + 1].t - im.t : 2).toFixed(3)}`);
lignes.push(`file '${images.at(-1).f.replace(/\\/g, "/")}'`);
writeFileSync(path.join(IMAGES, "liste.txt"), lignes.join("\n"));
console.log("images :", images.length, "· durée (s) :", (images.at(-1).t - images[0].t + 2).toFixed(1));
await nav.fermer();
