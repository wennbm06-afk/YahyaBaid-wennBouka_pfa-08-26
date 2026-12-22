/**
 * Composant LecteurCours : lecteur façon vidéo d'un mini-cours (COURS-1, 22/12/2026).
 *
 * Chaque étape « se joue » : la phrase citée s'affiche en sous-titre, l'exemple s'écrit dans une console, puis
 * l'étape suivante démarre. Commandes : lecture / pause, étape précédente / suivante, vitesse, barre
 * d'avancement cliquable, « Passer le cours » et, à la fin, « Commencer l'exercice ».
 * Si le système demande de réduire les animations, chaque étape s'affiche en entière et sans lecture automatique.
 * Calculs (durées, texte visible) : cours/animation.ts ; rythme : RYTHME_COURS de config.ts ; textes : textes/cours.ts.
 */
import { type MouseEvent, useEffect, useMemo, useState } from "react";

import { RYTHME_COURS, VITESSES_COURS } from "../config";
import { avancement, decouperCode, dureeEtape, numeroSection, vueAuTemps } from "../cours/animation";
import { NOMS_DOCUMENTS } from "../textes/aide";
import {
  BOUTON_COMMENCER,
  BOUTON_LECTURE,
  BOUTON_PASSER,
  BOUTON_PAUSE,
  BOUTON_PRECEDENTE,
  BOUTON_REJOUER,
  BOUTON_SUIVANTE,
  INTRODUCTION_COURS,
  LIBELLE_AVANCEMENT,
  LIBELLE_ETAPE,
  LIBELLE_VITESSE,
  PREFIXE_SECTION,
  PREFIXE_SOURCE,
  SURTITRE_COURS,
} from "../textes/cours";
import type { CoursPublic } from "../types/api";
import { TexteEnLigne } from "./ReponseMiseEnForme";

const ANIMATIONS_REDUITES = typeof window !== "undefined" && window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

interface ProprietesLecteur {
  cours: CoursPublic;
  /** Fin du cours : « Passer le cours » ou « Commencer l'exercice ». */
  surTerminer: () => void;
}

export function LecteurCours({ cours, surTerminer }: ProprietesLecteur) {
  const durees = useMemo(() => cours.etapes.map((e) => dureeEtape(e, RYTHME_COURS)), [cours]);
  const [etape, setEtape] = useState(0);
  const [temps, setTemps] = useState(ANIMATIONS_REDUITES ? durees[0] : 0);
  const [lecture, setLecture] = useState(!ANIMATIONS_REDUITES);
  const [vitesse, setVitesse] = useState(VITESSES_COURS[0]);
  const derniere = cours.etapes.length - 1;
  const fini = etape === derniere && temps >= durees[derniere];

  // Horloge : avance le temps de l'étape ; en fin d'étape, passe à la suivante, ou s'arrête à la dernière.
  useEffect(() => {
    if (!lecture) return undefined;
    const minuterie = window.setInterval(() => {
      setTemps((t) => t + RYTHME_COURS.pas * vitesse);
    }, RYTHME_COURS.pas);
    return () => window.clearInterval(minuterie);
  }, [lecture, vitesse]);

  // Seulement pendant la lecture : sans animation (étape affichée en entier), on n'enchaîne pas tout seul.
  useEffect(() => {
    if (!lecture || temps < durees[etape]) return;
    if (etape < derniere) {
      setEtape(etape + 1);
      setTemps(ANIMATIONS_REDUITES ? durees[etape + 1] : 0);
    } else {
      setLecture(false);
    }
  }, [lecture, temps, etape, derniere, durees]);

  function allerA(index: number): void {
    const cible = Math.max(0, Math.min(derniere, index));
    setEtape(cible);
    setTemps(ANIMATIONS_REDUITES ? durees[cible] : 0);
    if (!ANIMATIONS_REDUITES) setLecture(true);
  }

  function basculer(): void {
    if (fini) {
      allerA(0);
      return;
    }
    setLecture((l) => !l);
  }

  /** Clic sur la barre : va à l'étape qui correspond à la position cliquée. */
  function chercher(e: MouseEvent<HTMLDivElement>): void {
    const boite = e.currentTarget.getBoundingClientRect();
    const cible = ((e.clientX - boite.left) / boite.width) * durees.reduce((a, b) => a + b, 0);
    let cumul = 0;
    const index = durees.findIndex((d) => (cumul += d) > cible);
    allerA(index < 0 ? derniere : index);
  }

  const courante = cours.etapes[etape];
  const lignes = decouperCode(courante.code);
  const vue = vueAuTemps(lignes, temps, RYTHME_COURS);
  const fraction = avancement(durees, etape, temps);
  const document = NOMS_DOCUMENTS[cours.document] ?? cours.document;

  return (
    <section className="carte cours" aria-label={`${SURTITRE_COURS} : ${cours.nom}`}>
      <header className="cours__tete">
        <p className="surtitre">
          {SURTITRE_COURS} · {cours.competence_id}
        </p>
        <h2 className="cours__titre">{cours.nom}</h2>
        <p className="note">{INTRODUCTION_COURS}</p>
      </header>

      <div className="cours__ecran" onClick={basculer}>
        <p className="cours__section">
          {PREFIXE_SECTION}
          {numeroSection(courante.passage_id)} · {courante.titre_section}
        </p>
        {lignes.length > 0 && (
          <pre className="cours__console" aria-label={courante.code ?? undefined}>
            <code>
              {vue.lignes.map((l, i) => (
                <span key={i} className={l.saisie ? "cours__saisie" : "cours__sortie"}>
                  {l.texte}
                  {vue.enFrappe && i === vue.lignes.length - 1 && <span className="cours__curseur" aria-hidden="true" />}
                  {"\n"}
                </span>
              ))}
            </code>
          </pre>
        )}
        {courante.texte && (
          <p key={etape} className="cours__sous-titre" aria-live="polite">
            <TexteEnLigne texte={courante.texte} />
          </p>
        )}
      </div>

      <div
        className="cours__barre"
        role="progressbar"
        aria-label={LIBELLE_AVANCEMENT}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={Math.round(fraction * 100)}
        onClick={chercher}
      >
        <span className="cours__barre-remplie" style={{ width: `${fraction * 100}%` }} />
        {durees.slice(0, -1).map((_, i) => (
          <span key={i} className="cours__repere" style={{ left: `${avancement(durees, i + 1, 0) * 100}%` }} />
        ))}
      </div>

      <div className="cours__commandes">
        <button type="button" className="secondaire cours__icone" onClick={() => allerA(etape - 1)} disabled={etape === 0} aria-label={BOUTON_PRECEDENTE} title={BOUTON_PRECEDENTE}>
          ⏮
        </button>
        <button type="button" className="cours__icone" onClick={basculer} aria-label={fini ? BOUTON_REJOUER : lecture ? BOUTON_PAUSE : BOUTON_LECTURE} title={fini ? BOUTON_REJOUER : lecture ? BOUTON_PAUSE : BOUTON_LECTURE}>
          {fini ? "↺" : lecture ? "⏸" : "▶"}
        </button>
        <button type="button" className="secondaire cours__icone" onClick={() => allerA(etape + 1)} disabled={etape === derniere} aria-label={BOUTON_SUIVANTE} title={BOUTON_SUIVANTE}>
          ⏭
        </button>
        <span className="cours__compteur">
          {LIBELLE_ETAPE} {etape + 1} / {cours.etapes.length}
        </span>
        <span className="cours__vitesses" role="group" aria-label={LIBELLE_VITESSE}>
          {VITESSES_COURS.map((v) => (
            <button key={v} type="button" className={`cours__vitesse${v === vitesse ? " cours__vitesse--choisie" : ""}`} aria-pressed={v === vitesse} onClick={() => setVitesse(v)}>
              {String(v).replace(".", ",")}×
            </button>
          ))}
        </span>
        <span className="cours__espace" />
        {fini ? (
          <button type="button" onClick={surTerminer}>
            {BOUTON_COMMENCER}
          </button>
        ) : (
          <button type="button" className="secondaire" onClick={surTerminer}>
            {BOUTON_PASSER}
          </button>
        )}
      </div>

      <p className="note cours__source">
        {PREFIXE_SOURCE} {document} {cours.version}, {PREFIXE_SECTION}
        {numeroSection(courante.passage_id)} « {courante.titre_section} ».
      </p>
    </section>
  );
}
