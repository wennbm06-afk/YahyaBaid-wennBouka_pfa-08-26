// Pilotage d'un Chrome sans fenêtre par le protocole DevTools (captures et vidéo des livrables).
import { spawn } from "node:child_process";
import { mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";

export const attendre = (ms) => new Promise((r) => setTimeout(r, ms));

export async function ouvrirChrome({ largeur = 1440, hauteur = 900, port = 9400 + Math.floor(Math.random() * 400) } = {}) {
  const profil = mkdtempSync(path.join(tmpdir(), "pfa08_chrome_"));
  const chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", "--disable-gpu",
    "--hide-scrollbars", `--remote-debugging-port=${port}`, `--user-data-dir=${profil}`, `--window-size=${largeur},${hauteur}`,
    "--lang=fr-FR", "about:blank"], { stdio: "ignore" });
  let cibles;
  for (let i = 0; i < 80; i++) { try { cibles = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); break; } catch { await attendre(250); } }
  const ws = new WebSocket(cibles.find((c) => c.type === "page").webSocketDebuggerUrl);
  await new Promise((r) => (ws.onopen = r));
  let n = 0; const attentes = new Map(); const ecouteurs = new Map();
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data);
    if (d.id && attentes.has(d.id)) { attentes.get(d.id)(d.result ?? d.error); attentes.delete(d.id); }
    else if (d.method && ecouteurs.has(d.method)) ecouteurs.get(d.method)(d.params);
  };
  const cdp = (method, params = {}) => new Promise((r) => { const id = ++n; attentes.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
  await cdp("Page.enable"); await cdp("Runtime.enable");
  await cdp("Emulation.setDeviceMetricsOverride", { width: largeur, height: hauteur, deviceScaleFactor: 1, mobile: false });
  const evaluer = async (e) => (await cdp("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true }))?.result?.value;
  const nav = {
    cdp, evaluer, largeur, hauteur,
    on: (methode, f) => ecouteurs.set(methode, f),
    async aller(url, attendu) { await cdp("Page.navigate", { url }); if (attendu) await nav.attendreQue(attendu); },
    async attendreQue(e, max = 60000) {
      for (let t = 0; t < max; t += 250) { if (await evaluer(e)) return true; await attendre(250); }
      throw new Error("délai dépassé : " + e);
    },
    cliquer: (texte, selecteur = "button, a, [role=button]") => evaluer(`(() => { const b = [...document.querySelectorAll(${JSON.stringify(selecteur)})]
      .find((e) => e.textContent.trim().startsWith(${JSON.stringify(texte)}) && e.offsetParent !== null); if (b) b.click(); return !!b; })()`),
    async taper(selecteur, texte) { await evaluer(`document.querySelector(${JSON.stringify(selecteur)}).focus()`); await cdp("Input.insertText", { text: texte }); },
    async taille(l, h) { await cdp("Emulation.setDeviceMetricsOverride", { width: l, height: h, deviceScaleFactor: 1, mobile: false }); },
    async capturer(fichier, { hauteur: h, echelle = 1 } = {}) {
      if (h) await cdp("Emulation.setDeviceMetricsOverride", { width: nav.largeur, height: h, deviceScaleFactor: echelle, mobile: false });
      await attendre(600);
      const r = await cdp("Page.captureScreenshot", { format: "png" });
      writeFileSync(fichier, Buffer.from(r.data, "base64"));
    },
    async capturerElement(selecteur, fichier, echelle = 2) {
      const boite = await evaluer(`(() => { const r = document.querySelector(${JSON.stringify(selecteur)}).getBoundingClientRect(); return { x: r.x, y: r.y, width: r.width, height: r.height }; })()`);
      const r = await cdp("Page.captureScreenshot", { format: "png", clip: { ...boite, scale: echelle } });
      writeFileSync(fichier, Buffer.from(r.data, "base64"));
    },
    async fermer() { try { await cdp("Browser.close"); } catch {} chrome.kill(); await attendre(500); try { rmSync(profil, { recursive: true, force: true }); } catch {} },
  };
  return nav;
}

