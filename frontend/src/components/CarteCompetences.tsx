/**
 * Composant CarteCompetences : le noyau de compétences dessiné comme une carte, reliée par les prérequis.
 *
 * Chaque nœud porte un anneau rempli selon la connaissance estimée (BKT) ; sa couleur dit l'état : déclarée
 * maîtrisée (décision du tuteur, lue dans GET /etat depuis B1, 16/12/2026), en cours (déjà travaillée), ou non
 * travaillée (valeur a priori L0). La compétence de la
 * prochaine recommandation est signalée. Un clic (ou Entrée) sur un nœud affiche sa fiche sous la carte.
 * Depuis le 13/12/2026, la fiche permet de choisir la compétence comme objectif (ou de rendre la main au
 * tuteur) ; l'objectif et les prérequis que le tuteur propose de consolider sont marqués sur la carte.
 * PARCOURS-1 (22/12/2026) : compteur « réussis / total » sur chaque compétence travaillée ; une compétence quittée
 * avant d'en avoir réussi tous les exercices (choix d'un objectif) est marquée « incomplète ».
 * POURQUOI-1 (23/12/2026) : la compétence touchée est signalée au parent (surSelection), qui montre sous la carte
 * le « Pourquoi cet exercice ? » de l'exercice qu'elle donnerait.
 * Jalons : refonte « carnet de progression » (journal du 12/12/2026) ; objectif choisi (13/12/2026).
 */
import { useMemo, useState } from "react";

import { disposer } from "../carte/disposition";
import { GEOMETRIE_CARTE, LONGUEUR_ETIQUETTE_CARTE } from "../config";
import { LIBELLES_ARC, pourcentage } from "../format";
import * as P from "../textes/parcours";
import type { AvancementParcours, CompetencePublique } from "../types/api";

interface ProprietesCarteCompetences {
  /** Compétences à dessiner (le noyau). */
  competences: CompetencePublique[];
  /** Maîtrises observées (GET /etat) ; une compétence absente vaut L0. */
  maitrise: Record<string, number>;
  /** Compétences que le tuteur déclare maîtrisées (GET /etat). */
  declarees: string[];
  /** Exercices réussis et total par compétence (GET /etat, PARCOURS-1). */
  avancement: Record<string, AvancementParcours>;
  /** L0 (GET /competences). */
  maitriseInitiale: number;
  /** Compétence de la prochaine recommandation, ou null. */
  competenceVisee: string | null;
  /** Objectif choisi par l'apprenant, ou null si le tuteur choisit. */
  objectif: string | null;
  /** Prérequis que le tuteur propose de consolider avant l'objectif (identifiants). */
  prerequisProposes: string[];
  /** Choisit une compétence comme objectif ; null rend la main au tuteur. */
  surChoixObjectif: (competence: string | null) => void;
  /** Facultatif : appelé quand l'apprenant touche une compétence (sa fiche s'ouvre). */
  surSelection?: (competence: string) => void;
}

/** État d'une compétence, qui fixe sa couleur sur la carte et dans la légende. */
type EtatCompetence = "maitrisee" | "en-cours" | "a-priori";

const LIBELLES_ETAT: Record<EtatCompetence, string> = {
  maitrisee: "déclarée maîtrisée",
  "en-cours": "en cours",
  "a-priori": "pas encore travaillée",
};

/** Coupe un nom trop long pour tenir sous son nœud. */
function etiquette(nom: string): string {
  return nom.length > LONGUEUR_ETIQUETTE_CARTE ? `${nom.slice(0, LONGUEUR_ETIQUETTE_CARTE - 1).trimEnd()}…` : nom;
}

/** Carte du noyau, légende et fiche de la compétence choisie. */
export function CarteCompetences({
  competences,
  maitrise,
  declarees,
  avancement,
  maitriseInitiale,
  competenceVisee,
  objectif,
  prerequisProposes,
  surChoixObjectif,
  surSelection,
}: ProprietesCarteCompetences) {
  const disposition = useMemo(() => disposer(competences, GEOMETRIE_CARTE), [competences]);
  const [selection, setSelection] = useState<string | null>(objectif ?? competenceVisee);
  const { rayon } = GEOMETRIE_CARTE;
  /** Ouvre la fiche d'une compétence et le signale au parent. */
  const choisir = (id: string): void => {
    setSelection(id);
    surSelection?.(id);
  };
  const circonference = 2 * Math.PI * rayon;

  const valeur = (id: string) => maitrise[id] ?? maitriseInitiale;
  const etat = (id: string): EtatCompetence =>
    !(id in maitrise) ? "a-priori" : declarees.includes(id) ? "maitrisee" : "en-cours";
  const choisie = competences.find((c) => c.id === selection) ?? null;
  // Travaillée, pas finie, et ni l'exercice prochain ni l'objectif : l'apprenant l'a quittée (PARCOURS-1).
  const incomplete = (id: string) => {
    const a = avancement[id];
    return id in maitrise && a !== undefined && a.valides < a.total && id !== competenceVisee && id !== objectif;
  };
  const compteur = (id: string) => (id in maitrise && avancement[id] ? `${avancement[id].valides}/${avancement[id].total}` : null);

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
            const estObjectif = c.id === objectif;
            const propose = prerequisProposes.includes(c.id);
            const classes = [
              "noeud",
              `noeud--${e}`,
              visee && "noeud--vise",
              c.id === selection && "noeud--choisi",
              estObjectif && "noeud--objectif",
              propose && "noeud--propose",
              incomplete(c.id) && "noeud--incomplete",
            ].filter(Boolean);
            return (
              <g
                key={c.id}
                className={classes.join(" ")}
                transform={`translate(${n.x} ${n.y})`}
                tabIndex={0}
                role="button"
                aria-pressed={c.id === selection}
                aria-label={`${c.id} ${c.nom} : ${pourcentage(valeur(c.id))}, ${LIBELLES_ETAT[e]}${estObjectif ? ", votre objectif" : ""}${propose ? ", prérequis proposé" : ""}${visee ? ", prochain défi" : ""}${compteur(c.id) ? `, ${compteur(c.id)} exercices réussis` : ""}${incomplete(c.id) ? `, ${P.LIBELLE_INCOMPLETE}` : ""}`}
                onClick={() => choisir(c.id)}
                onKeyDown={(ev) => {
                  if (ev.key === "Enter" || ev.key === " ") {
                    ev.preventDefault();
                    choisir(c.id);
                  }
                }}
              >
                <title>{`${c.nom} — ${pourcentage(valeur(c.id))}`}</title>
                {visee && <circle className="noeud__halo" r={rayon + 9} />}
                {incomplete(c.id) && <circle className="noeud__incomplet" r={rayon + 6} />}
                <circle className="noeud__fond" r={rayon} />
                {/* Anneau : arc proportionnel à la connaissance estimée, départ en haut (rotation de −90°). */}
                <circle
                  className="noeud__anneau"
                  r={rayon}
                  strokeDasharray={`${circonference * valeur(c.id)} ${circonference}`}
                  transform="rotate(-90)"
                />
                {/* Avec un compteur, l'identifiant remonte pour lui laisser la place dans le nœud. */}
                <text className="noeud__id" dy="0.35em" y={compteur(c.id) ? -rayon * 0.16 : 0}>
                  {c.id}
                </text>
                {compteur(c.id) && (
                  <text className="noeud__compteur" y={rayon * 0.5}>
                    {compteur(c.id)}
                  </text>
                )}
                <text className="noeud__nom" y={rayon + 17}>
                  {etiquette(c.nom)}
                </text>
                {/* Un seul drapeau : « objectif » prime sur « prochain défi » (l'exercice de l'objectif est le défi). */}
                {(estObjectif || visee) && (
                  <text className={`noeud__drapeau${estObjectif ? " noeud__drapeau--objectif" : ""}`} y={-rayon - 15}>
                    {estObjectif ? "objectif" : "prochain défi"}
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
        {prerequisProposes.length > 0 && <span className="legende__item legende__item--propose">prérequis proposé</span>}
        {competences.some((c) => incomplete(c.id)) && (
          <span className="legende__item legende__item--incomplete">{P.LEGENDE_INCOMPLETE}</span>
        )}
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
          {avancement[choisie.id] && (
            <p className="note">
              {P.FICHE_AVANCEMENT.replace("{v}", String(avancement[choisie.id].valides)).replace("{t}", String(avancement[choisie.id].total))}
              {incomplete(choisie.id) && ` · ${P.FICHE_INCOMPLETE}`}
            </p>
          )}
          <div className="fiche__actions">
            {choisie.id === objectif ? (
              <button type="button" className="secondaire" onClick={() => surChoixObjectif(null)}>
                Laisser le tuteur choisir
              </button>
            ) : (
              <button type="button" onClick={() => surChoixObjectif(choisie.id)}>
                Travailler cette compétence
              </button>
            )}
          </div>
        </div>
      )}
    </figure>
  );
}
