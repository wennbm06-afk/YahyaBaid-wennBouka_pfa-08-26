/**
 * Historique des réponses, dans la page Profil (HISTO-1, 23/12/2026, demande du binôme).
 *
 * Lit GET /historique (la plus récente d'abord). Chaque réponse est une ligne repliée : date, verdict, compétence,
 * exercice (et son origine pour une variante), marque « correction vue » ; ouverte, elle montre l'énoncé et le code
 * envoyé. Le filtre « À revoir » ne garde que les réponses qui n'ont pas passé les tests, ou qui n'ont pas été
 * comptées (incident, HISTO-2 : à renvoyer).
 */
import { useState } from "react";

import { lireHistorique } from "../api/tuteur";
import { dateHeure } from "../format";
import { useAppel } from "../hooks/useAppel";
import * as T from "../textes/historique";
import type { ReponseHistorique } from "../types/historique";
import { Chargement, MessageErreur } from "./Etat";

type Filtre = "tout" | "erreurs";

interface Props {
  apprenantId: string;
  nomCompetence: (id: string) => string;
}

/** Une réponse, repliée par défaut. */
function Ligne({ r, nomCompetence }: { r: ReponseHistorique; nomCompetence: (id: string) => string }) {
  return (
    <li className={`historique__ligne historique__ligne--${!r.comptee ? "incident" : r.correct ? "juste" : "faux"}`}>
      <details>
        <summary className="historique__resume">
          <span className="historique__date">{dateHeure(r.horodatage)}</span>
          <span className={`historique__verdict historique__verdict--${!r.comptee ? "incident" : r.correct ? "juste" : "faux"}`}>
            {T.LIBELLES_VERDICT[r.statut_execution]}
          </span>
          <span className="historique__exercice">
            {r.competence ? `${r.competence} · ${nomCompetence(r.competence)}` : r.exercice_id}
            <span className="historique__id"> — {r.exercice_id}</span>
          </span>
          {r.origine !== r.exercice_id && <span className="historique__marque">{T.MARQUE_VARIANTE.replace("{o}", r.origine)}</span>}
          {r.correction_vue && <span className="historique__marque">{T.MARQUE_CORRECTION_VUE}</span>}
        </summary>
        <div className="historique__detail">
          {r.enonce && (
            <>
              <p className="historique__titre">{T.TITRE_ENONCE}</p>
              <p>{r.enonce}</p>
            </>
          )}
          <p className="historique__titre">{T.TITRE_CODE}</p>
          <pre className="historique__code">
            <code>{r.code}</code>
          </pre>
        </div>
      </details>
    </li>
  );
}

export function HistoriqueReponses({ apprenantId, nomCompetence }: Props) {
  const { chargement, donnees, erreur, relancer } = useAppel(() => lireHistorique(apprenantId), [apprenantId]);
  const [filtre, setFiltre] = useState<Filtre>("tout");

  let contenu;
  if (chargement) contenu = <Chargement texte={T.CHARGEMENT_HISTORIQUE} />;
  else if (erreur || !donnees) contenu = <MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />;
  else {
    const { reponses, reponses_max } = donnees;
    const montrees = filtre === "erreurs" ? reponses.filter((r) => !r.correct) : reponses;
    const justes = reponses.filter((r) => r.correct).length;
    const comptees = reponses.filter((r) => r.comptee).length;
    contenu =
      reponses.length === 0 ? (
        <p>{T.AUCUNE_REPONSE}</p>
      ) : (
        <>
          <div className="historique__barre">
            <div className="historique__filtres" role="group" aria-label={T.TITRE_HISTORIQUE}>
              {(["tout", "erreurs"] as const).map((f) => (
                <button key={f} type="button" className={`historique__filtre${filtre === f ? " historique__filtre--actif" : ""}`}
                        aria-pressed={filtre === f} onClick={() => setFiltre(f)}>
                  {f === "tout" ? T.FILTRE_TOUT : T.FILTRE_ERREURS}
                </button>
              ))}
            </div>
            <span className="note">{T.RESUME_HISTORIQUE.replace("{n}", String(justes)).replace("{t}", String(comptees))}</span>
          </div>
          {montrees.length === 0 ? (
            <p>{T.AUCUNE_ERREUR}</p>
          ) : (
            <ul className="historique__liste">
              {montrees.map((r, i) => (
                <Ligne key={`${i}-${r.horodatage}-${r.exercice_id}`} r={r} nomCompetence={nomCompetence} />
              ))}
            </ul>
          )}
          <p className="note">
            {T.NOTE_NON_COMPTES}
            {reponses.length >= reponses_max && ` ${T.NOTE_LIMITE.replace("{n}", String(reponses_max))}`}
          </p>
        </>
      );
  }

  return (
    <section className="carte historique" aria-labelledby="historique-titre">
      <h3 id="historique-titre" className="carte__titre">
        {T.TITRE_HISTORIQUE}
      </h3>
      <p className="note">{T.INTRO_HISTORIQUE}</p>
      {contenu}
    </section>
  );
}
