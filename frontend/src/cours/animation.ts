/**
 * Animation d'une étape de mini-cours (COURS-1, 22/12/2026) : calcul pur, sans rendu ni horloge.
 *
 * Une étape montre une phrase citée et un exemple de code du tutoriel. L'exemple « se joue » comme dans une
 * console : les lignes saisies (« >>> », « ... ») s'écrivent caractère par caractère, les lignes affichées par
 * Python apparaissent d'un coup. Un exemple sans invite (code d'un fichier) est entièrement saisi.
 * Durées : RYTHME_COURS de config.ts. Le lecteur (components/LecteurCours.tsx) avance le temps ; ce module dit
 * seulement ce qui est visible à un instant donné.
 */
import type { EtapeCours } from "../types/api";

/** Une ligne de l'exemple : saisie (tapée) ou sortie (affichée par Python). */
export interface LigneCode {
  texte: string;
  saisie: boolean;
}

/** Durées utilisées par le calcul (voir RYTHME_COURS). */
export interface Rythme {
  caractere: number;
  sortie: number;
  mot: number;
  pause: number;
  minimum: number;
}

const INVITES = [">>>", "..."];

function estInvite(ligne: string): boolean {
  const debut = ligne.trimStart();
  return INVITES.some((i) => debut === i || debut.startsWith(`${i} `));
}

/** Découpe l'exemple en lignes saisies et lignes affichées. */
export function decouperCode(code: string | null): LigneCode[] {
  if (!code) return [];
  const lignes = code.replace(/\n+$/, "").split("\n");
  const avecInvites = lignes.some(estInvite);
  return lignes.map((texte) => ({ texte, saisie: avecInvites ? estInvite(texte) : true }));
}

function dureeLigne(ligne: LigneCode, r: Rythme): number {
  return ligne.saisie ? Math.max(1, ligne.texte.length) * r.caractere : r.sortie;
}

/** Durée de l'exemple joué en entier. */
export function dureeCode(lignes: LigneCode[], r: Rythme): number {
  return lignes.reduce((total, l) => total + dureeLigne(l, r), 0);
}

/** Temps de lecture de la phrase citée. */
export function dureeLecture(texte: string | null, r: Rythme): number {
  return texte ? texte.split(/\s+/).filter(Boolean).length * r.mot : 0;
}

/** Durée totale d'une étape : le plus long de la frappe et de la lecture, puis une pause ; jamais sous le minimum. */
export function dureeEtape(etape: EtapeCours, r: Rythme): number {
  const lignes = decouperCode(etape.code);
  return Math.max(r.minimum, Math.max(dureeCode(lignes, r), dureeLecture(etape.texte, r)) + r.pause);
}

/** Ce qui est visible de l'exemple au temps t (ms depuis le début de l'étape). */
export interface VueCode {
  lignes: LigneCode[];   // lignes visibles ; la dernière peut être partielle (en cours de frappe)
  enFrappe: boolean;     // vrai tant qu'une ligne s'écrit : le curseur clignote
}

export function vueAuTemps(lignes: LigneCode[], t: number, r: Rythme): VueCode {
  const visibles: LigneCode[] = [];
  let debut = 0;
  for (const ligne of lignes) {
    const duree = dureeLigne(ligne, r);
    if (t >= debut + duree) {
      visibles.push(ligne);
    } else {
      if (ligne.saisie) {
        const n = Math.floor((t - debut) / r.caractere);
        visibles.push({ texte: ligne.texte.slice(0, Math.max(0, n)), saisie: true });
      }
      return { lignes: visibles, enFrappe: ligne.saisie };
    }
    debut += duree;
  }
  return { lignes: visibles, enFrappe: false };
}

/** Numéro de la section citée (« introduction#3.1.1 » -> « 3.1.1 »). */
export function numeroSection(passageId: string): string {
  const i = passageId.indexOf("#");
  return i >= 0 ? passageId.slice(i + 1) : passageId;
}

/** Position dans le cours (étape, temps dans l'étape) -> fraction du cours entier écoulée, entre 0 et 1. */
export function avancement(durees: number[], etape: number, t: number): number {
  const total = durees.reduce((a, b) => a + b, 0);
  if (total === 0) return 0;
  const passe = durees.slice(0, etape).reduce((a, b) => a + b, 0) + Math.min(t, durees[etape] ?? 0);
  return Math.min(1, passe / total);
}
