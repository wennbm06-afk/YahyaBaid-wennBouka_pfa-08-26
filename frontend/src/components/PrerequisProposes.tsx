/**
 * Composant PrerequisProposes : les prérequis encore fragiles que le tuteur PROPOSE de consolider avant
 * l'objectif. L'apprenant reste libre : chaque ligne offre un détour (« Faire cet exercice »), rien n'est imposé.
 *
 * Liste calculée par le backend (tuteur/objectif.py) : prérequis du chemin non maîtrisés, triés par score P2.
 * Jalon : objectif choisi par l'apprenant (journal du 13/12/2026).
 */
import { pourcentage } from "../format";
import type { PrerequisPropose } from "../types/api";
import * as E from "../textes/exercice";

interface ProprietesPrerequisProposes {
  prerequis: PrerequisPropose[];
  /** Objectif auquel ces prérequis mènent. */
  objectif: string;
  nomCompetence: (id: string) => string;
  /** Maîtrises exactes (GET /etat) : même valeur que sur la carte (voir CarteJustification). */
  maitrisesExactes: Record<string, number>;
  /** Lance le détour par l'exercice proposé pour ce prérequis. */
  surDetour: (prerequis: PrerequisPropose) => void;
}

/** Carte « Consolider d'abord ? » ; rien n'est affiché s'il n'y a aucun prérequis à proposer. */
export function PrerequisProposes({ prerequis, objectif, nomCompetence, maitrisesExactes, surDetour }: ProprietesPrerequisProposes) {
  if (prerequis.length === 0) return null;
  return (
    <section className="carte prerequis-proposes">
      <h3 className="carte__titre">{E.TITRE_PREREQUIS}</h3>
      <p className="note">{E.TEXTE_PREREQUIS.replace("{o}", objectif)}</p>
      <ul className="prerequis-proposes__liste">
        {prerequis.map((p) => (
          <li key={p.competence} className="prerequis-propose">
            <span className="pastille">{p.competence}</span>
            <span className="prerequis-propose__nom">
              {nomCompetence(p.competence)}
              <span className="note">
                {pourcentage(maitrisesExactes[p.competence] ?? p.maitrise)} · {p.direct ? E.PREREQUIS_DIRECT : E.PREREQUIS_AMONT}
              </span>
            </span>
            <button type="button" className="secondaire" onClick={() => surDetour(p)}>
              {E.BOUTON_FAIRE_EXERCICE}
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
