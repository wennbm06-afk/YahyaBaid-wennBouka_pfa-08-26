/**
 * Écran « exercice recommandé » : énoncé et note du tuteur à gauche, éditeur, « Soumettre » et résultat à droite.
 *
 * Parcours : GET /recommandations (exercice choisi par le tuteur, enregistré) -> GET /exercices/{id} (énoncé,
 * sans tests) -> POST /interactions (correction isolée et mise à jour de la maîtrise) -> « Exercice suivant ».
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression » (12/12/2026).
 */
import { useState } from "react";

import { lireEtat, lireExercice, lireRecommandation, lireReferentiel, soumettreReponse } from "../api/tuteur";
import { CarteJustification } from "../components/CarteJustification";
import { Difficulte } from "../components/Difficulte";
import { EditeurCode } from "../components/EditeurCode";
import { Chargement, MessageErreur } from "../components/Etat";
import { ResultatSoumission } from "../components/ResultatSoumission";
import { CODE_INITIAL } from "../config";
import { useAppel } from "../hooks/useAppel";
import type { EtatApprenant, ExercicePublic, Recommandation, ReferentielPublic, ResultatInteraction } from "../types/api";

/**
 * Données nécessaires à l'écran : recommandation, exercice recommandé (s'il y en a un), référentiel, et état de
 * l'apprenant (maîtrises exactes, pour afficher la justification sans double arrondi, comme la progression).
 */
interface DonneesExercice {
  recommandation: Recommandation;
  exercice: ExercicePublic | null;
  referentiel: ReferentielPublic;
  etat: EtatApprenant;
}

/** Charge la recommandation puis l'exercice qu'elle désigne ; référentiel et état sont chargés en parallèle. */
async function chargerExercice(apprenantId: string): Promise<DonneesExercice> {
  const [recommandation, referentiel, etat] = await Promise.all([
    lireRecommandation(apprenantId),
    lireReferentiel(),
    lireEtat(apprenantId),
  ]);
  const exercice = recommandation.exercice_id ? await lireExercice(recommandation.exercice_id) : null;
  return { recommandation, exercice, referentiel, etat };
}

/** Écran d'exercice pour l'apprenant donné. */
export function Exercice({ apprenantId }: { apprenantId: string }) {
  const [tour, setTour] = useState(0); // incrémenté par « Exercice suivant » : relance la recommandation
  const { chargement, donnees, erreur, relancer } = useAppel(() => chargerExercice(apprenantId), [apprenantId, tour]);
  const [code, setCode] = useState(CODE_INITIAL);
  const [envoi, setEnvoi] = useState(false);
  const [resultat, setResultat] = useState<ResultatInteraction | null>(null);
  const [erreurEnvoi, setErreurEnvoi] = useState<string | null>(null);
  // Clé d'idempotence de la soumission en cours : gardée si l'envoi échoue, pour qu'une nouvelle tentative
  // ne soit pas comptée deux fois par le backend ; renouvelée après une réponse reçue.
  const [requeteId, setRequeteId] = useState(() => crypto.randomUUID());
  // Maîtrise de la compétence avant la dernière soumission, et après (null : pas encore de soumission sur
  // cet exercice ; on part alors de la valeur de la justification). Sert à animer « avant -> après ».
  const [maitriseAvant, setMaitriseAvant] = useState<number | null>(null);
  const [maitriseCourante, setMaitriseCourante] = useState<number | null>(null);

  if (chargement) return <Chargement texte="Le tuteur choisit votre prochain défi…" />;
  if (erreur || !donnees) return <MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />;

  const { recommandation, exercice, referentiel, etat } = donnees;
  const nomCompetence = (id: string) => referentiel.competences.find((c) => c.id === id)?.nom ?? id;

  if (!exercice) {
    return (
      <div className="exercice exercice--vide">
        <CarteJustification recommandation={recommandation} nomCompetence={nomCompetence} maitrisesExactes={etat.maitrise} />
      </div>
    );
  }

  // Maîtrise connue avant la prochaine soumission : la dernière reçue, sinon celle de l'état, sinon celle de la
  // justification (la recommandation porte sur la compétence de l'exercice), sinon L0.
  const j = recommandation.justification;
  const maitriseDepart =
    maitriseCourante ?? etat.maitrise[exercice.competence] ?? (j.competence === exercice.competence ? j.maitrise : undefined) ?? referentiel.maitrise_initiale;

  async function soumettre(): Promise<void> {
    if (!exercice) return;
    setEnvoi(true);
    setErreurEnvoi(null);
    try {
      const reponse = await soumettreReponse({ apprenant_id: apprenantId, exercice_id: exercice.id, code, requete_id: requeteId });
      setMaitriseAvant(maitriseDepart);
      setMaitriseCourante(reponse.maitrise.l_prior_suivant);
      setResultat(reponse);
      setRequeteId(crypto.randomUUID());
    } catch (e) {
      setErreurEnvoi(e instanceof Error ? e.message : String(e));
    } finally {
      setEnvoi(false);
    }
  }

  function exerciceSuivant(): void {
    setResultat(null);
    setErreurEnvoi(null);
    setCode(CODE_INITIAL);
    setMaitriseAvant(null);
    setMaitriseCourante(null);
    setTour((n) => n + 1);
  }

  return (
    <div className="exercice">
      <aside className="exercice__defi">
        <section className="carte defi">
          <div className="defi__meta">
            <span className="pastille">{exercice.competence}</span>
            <Difficulte niveau={exercice.difficulte} />
          </div>
          <h2 className="defi__titre">{nomCompetence(exercice.competence)}</h2>
          <p className="defi__identifiant">Exercice {exercice.id}</p>
          <p className="enonce">{exercice.enonce}</p>
          {exercice.prerequis_mobilises.length > 0 && (
            <p className="note">Mobilise aussi : {exercice.prerequis_mobilises.map((id) => `${id} · ${nomCompetence(id)}`).join(", ")}</p>
          )}
        </section>
        <CarteJustification recommandation={recommandation} nomCompetence={nomCompetence} maitrisesExactes={etat.maitrise} />
      </aside>

      <div className="exercice__travail">
        <section className="carte poste">
          <div className="poste__onglet">
            <span className="poste__fichier">solution.py</span>
            <span className="note">Python 3 · tabulation = 4 espaces</span>
          </div>
          <EditeurCode valeur={code} surChangement={setCode} lectureSeule={envoi} />
          <div className="actions">
            <p className="note actions__aide">Votre code est exécuté et testé sur le serveur, dans un bac à sable.</p>
            {resultat && (
              <button type="button" className="secondaire" onClick={exerciceSuivant}>
                Exercice suivant
              </button>
            )}
            <button type="button" onClick={soumettre} disabled={envoi || code.trim() === ""}>
              {envoi ? "Correction en cours…" : "Soumettre"}
            </button>
          </div>
        </section>

        {erreurEnvoi && <MessageErreur message={erreurEnvoi} />}
        {resultat && maitriseAvant !== null && (
          <ResultatSoumission
            key={resultat.interaction_id} // nouvelle soumission : l'animation repart de la valeur d'avant
            resultat={resultat}
            maitriseAvant={maitriseAvant}
            seuil={referentiel.seuil_maitrise}
            nomCompetence={nomCompetence(resultat.maitrise.competence_id)}
          />
        )}
      </div>
    </div>
  );
}
