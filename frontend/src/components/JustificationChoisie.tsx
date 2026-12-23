/**
 * « Pourquoi cet exercice ? » sous la carte, selon la compétence touchée (POURQUOI-1, 23/12/2026, demande du binôme :
 * « quand je change mon choix, le pourquoi cet exercice doit changer selon l'exercice choisi »).
 *
 * * Aucune compétence touchée, ou celle du prochain défi : la note du tuteur, comme avant (bouton « Relever le défi »).
 * * Une autre compétence : la note de l'exercice que le tuteur proposerait si elle devenait l'objectif. Elle est lue
 *   par l'aperçu (GET /recommandations/{id}/apercu?objectif=…), qui n'enregistre rien : toucher une compétence ne
 *   change ni l'objectif ni le parcours. Le bouton « Travailler cette compétence » en fait l'objectif.
 */
import { Link } from "react-router";

import { lireApercuRecommandation } from "../api/tuteur";
import { useAppel } from "../hooks/useAppel";
import { BOUTON_RELEVER, BOUTON_TRAVAILLER, CHARGEMENT_SELECTION, PREAMBULE_SELECTION } from "../textes/motivation";
import type { Recommandation } from "../types/api";
import { CarteJustification } from "./CarteJustification";
import { Chargement, MessageErreur } from "./Etat";

interface Props {
  apprenantId: string;
  /** Recommandation du tuteur pour l'objectif courant (aperçu chargé par la page). */
  recommandation: Recommandation;
  /** Compétence touchée sur la carte, ou null. */
  selection: string | null;
  /** Compétence de la recommandation du tuteur, ou null. */
  competenceVisee: string | null;
  nomCompetence: (id: string) => string;
  maitrisesExactes: Record<string, number>;
  /** Fait de la compétence l'objectif et mène à son exercice. */
  travailler: (competence: string) => void;
}

/** Note de l'exercice que donnerait la compétence touchée (aperçu, rien d'enregistré). */
function NoteSelection({ apprenantId, selection, nomCompetence, maitrisesExactes, travailler }: Omit<Props, "recommandation" | "competenceVisee"> & { selection: string }) {
  const { chargement, donnees, erreur, relancer } = useAppel(() => lireApercuRecommandation(apprenantId, selection), [apprenantId, selection]);
  if (chargement) return <Chargement texte={CHARGEMENT_SELECTION} />;
  if (erreur || !donnees) return <MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />;
  return (
    <CarteJustification
      recommandation={donnees}
      nomCompetence={nomCompetence}
      maitrisesExactes={maitrisesExactes}
      preambule={PREAMBULE_SELECTION.replace("{c}", `${selection} · ${nomCompetence(selection)}`)}
      action={
        donnees.statut === "ok" && (
          <button type="button" onClick={() => travailler(selection)}>
            {BOUTON_TRAVAILLER}
          </button>
        )
      }
    />
  );
}

export function JustificationChoisie(props: Props) {
  const { recommandation, selection, competenceVisee, nomCompetence, maitrisesExactes } = props;
  if (selection && selection !== competenceVisee) {
    // key : changer de compétence remet la note à zéro (pas d'ancienne note affichée pendant le chargement).
    return <NoteSelection key={selection} {...props} selection={selection} />;
  }
  return (
    <CarteJustification
      recommandation={recommandation}
      nomCompetence={nomCompetence}
      maitrisesExactes={maitrisesExactes}
      action={
        recommandation.statut === "ok" && (
          <Link className="bouton" to="/exercice">
            {BOUTON_RELEVER}
          </Link>
        )
      }
    />
  );
}
