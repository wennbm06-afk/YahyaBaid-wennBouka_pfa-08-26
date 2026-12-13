/**
 * Composant CarteCompetences : le noyau de compétences dessiné comme une carte, reliée par les prérequis.
 *
 * Chaque nœud porte un anneau rempli selon la maîtrise estimée (BKT) ; sa couleur dit l'état : maîtrisée
 * (au-delà du seuil), en cours (déjà travaillée), ou non travaillée (valeur a priori L0). La compétence de la
 * prochaine recommandation est signalée. Un clic (ou Entrée) sur un nœud affiche sa fiche sous la carte.
 * Jalon : refonte de l'interface « carnet de progression » (journal du 12/12/2026).
 */
import { useMemo, useState } from "react";

import { disposer } from "../carte/disposition";
import { GEOMETRIE_CARTE, LONGUEUR_ETIQUETTE_CARTE } from "../config";
import { LIBELLES_ARC, pourcentage } from "../format";
import type { CompetencePublique } from "../types/api";

interface ProprietesCarteCompetences {
  /** Compétences à dessiner (le noyau). */
  competences: CompetencePublique[];
  /** Maîtrises observées (GET /etat) ; une compétence absente vaut L0. */
  maitrise: Record<string, number>;
  /** Seuil de maîtrise et L0 (GET /competences). */
  seuil: number;
  maitriseInitiale: number;
  /** Compétence de la prochaine recommandation, ou null. */
  competenceVisee: string | null;
}

/** État d'une compétence, qui fixe sa couleur sur la carte et dans la légende. */
type EtatCompetence = "maitrisee" | "en-cours" | "a-priori";

const LIBELLES_ETAT: Record<EtatCompetence, string> = {
  maitrisee: "maîtrisée",
  "en-cours": "en cours",
  "a-priori": "pas encore travaillée",
};

/** Coupe un nom trop long pour tenir sous son nœud. */
function etiquette(nom: string): string {
  return nom.length > LONGUEUR_ETIQUETTE_CARTE ? `${nom.slice(0, LONGUEUR_ETIQUETTE_CARTE - 1).trimEnd()}…` : nom;
}

/** Carte du noyau, légende et fiche de la compétence choisie. */
export function CarteCompetences({ competences, maitrise, seuil, maitriseInitiale, competenceVisee }: ProprietesCarteCompetences) {
  const disposition = useMemo(() => disposer(competences, GEOMETRIE_CARTE), [competences]);
  const [selection, setSelection] = useState<string | null>(competenceVisee);
  const { rayon } = GEOMETRIE_CARTE;
  const circonference = 2 * Math.PI * rayon;

  const valeur = (id: string) => maitrise[id] ?? maitriseInitiale;
  const etat = (id: string): EtatCompetence =>
    !(id in maitrise) ? "a-priori" : valeur(id) >= seuil ? "maitrisee" : "en-cours";
  const choisie = competences.find((c) => c.id === selection) ?? null;

  return (
    <figure className="carte-competences">
      <div className="carte-competences__defilement">
        <svg
          viewBox={`0 0 ${disposition.largeur} ${disposition.hauteur}`}
          style={{ minWidth: `${disposition.largeur * 0.72}px` }}
          role="group"
          aria-label="Carte des compétences du noyau, reliées par leurs prérequis"
        >
          {disposition.arcs.map((arc) => {
            const a = disposition.noeuds.get(arc.source)!;
            const b = disposition.noeuds.get(arc.cible)!;
            // Courbe de Bézier horizontale : départ au bord droit de la source, arrivée au bord gauche de la cible.
            const x1 = a.x + rayon, x2 = b.x - rayon, dx = (x2 - x1) / 2;
            const actif = arc.cible === selection || arc.source === selection;
            return (
              <path
                key={`${arc.source}-${arc.cible}`}
                className={`arc arc--${arc.type}${actif ? " arc--actif" : ""}`}
                d={`M ${x1} ${a.y} C ${x1 + dx} ${a.y}, ${x2 - dx} ${b.y}, ${x2} ${b.y}`}
              />
            );
          })}
          {competences.map((c) => {
            const n = disposition.noeuds.get(c.id)!;
            const e = etat(c.id);
            const visee = c.id === competenceVisee;
            return (
              <g
                key={c.id}
                className={`noeud noeud--${e}${visee ? " noeud--vise" : ""}${c.id === selection ? " noeud--choisi" : ""}`}
                transform={`translate(${n.x} ${n.y})`}
                tabIndex={0}
                role="button"
                aria-pressed={c.id === selection}
                aria-label={`${c.id} ${c.nom} : ${pourcentage(valeur(c.id))}, ${LIBELLES_ETAT[e]}${visee ? ", prochain défi" : ""}`}
                onClick={() => setSelection(c.id)}
                onKeyDown={(ev) => {
                  if (ev.key === "Enter" || ev.key === " ") {
                    ev.preventDefault();
                    setSelection(c.id);
                  }
                }}
              >
                <title>{`${c.nom} — ${pourcentage(valeur(c.id))}`}</title>
                {visee && <circle className="noeud__halo" r={rayon + 9} />}
                <circle className="noeud__fond" r={rayon} />
                {/* Anneau de maîtrise : arc proportionnel à la maîtrise, départ en haut (rotation de −90°). */}
                <circle
                  className="noeud__anneau"
                  r={rayon}
                  strokeDasharray={`${circonference * valeur(c.id)} ${circonference}`}
                  transform="rotate(-90)"
                />
                <text className="noeud__id" dy="0.35em">
                  {c.id}
                </text>
                <text className="noeud__nom" y={rayon + 17}>
                  {etiquette(c.nom)}
                </text>
                {visee && (
                  <text className="noeud__drapeau" y={-rayon - 15}>
                    prochain défi
                  </text>
                )}
              </g>
            );
          })}
        </svg>
      </div>

      <figcaption className="legende">
        {(Object.keys(LIBELLES_ETAT) as EtatCompetence[]).map((e) => (
          <span key={e} className={`legende__item legende__item--${e}`}>
            {LIBELLES_ETAT[e]}
          </span>
        ))}
        <span className="legende__item legende__item--arc-obligatoire">prérequis obligatoire</span>
        <span className="legende__item legende__item--arc-recommandee">recommandé</span>
      </figcaption>

      {choisie && (
        <div className={`fiche fiche--${etat(choisie.id)}`} aria-live="polite">
          <div className="fiche__tete">
            <span className="pastille">{choisie.id}</span>
            <h3>{choisie.nom}</h3>
            <span className="fiche__valeur">{pourcentage(valeur(choisie.id))}</span>
          </div>
          <p>{choisie.description}</p>
          <p className="note">
            {LIBELLES_ETAT[etat(choisie.id)]}
            {choisie.prerequis.length > 0 &&
              ` · s'appuie sur ${choisie.prerequis.map((p) => `${p.source} (${LIBELLES_ARC[p.type]})`).join(", ")}`}
          </p>
        </div>
      )}
    </figure>
  );
}
