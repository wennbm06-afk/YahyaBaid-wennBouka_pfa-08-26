/**
 * Écran « exercice recommandé » : énoncé, éditeur de code, bouton « Soumettre », résultat des tests.
 *
 * Parcours : GET /recommandations (exercice choisi par le tuteur) -> GET /exercices/{id} (énoncé, sans tests)
 * -> POST /interactions (correction isolée et mise à jour de la maîtrise) -> « Exercice suivant ».
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import { useState } from "react";

import { lireExercice, lireRecommandation, lireReferentiel, soumettreReponse } from "../api/tuteur";
import { CarteJustification } from "../components/CarteJustification";
import { EditeurCode } from "../components/EditeurCode";
import { Chargement, MessageErreur } from "../components/Etat";
import { ResultatSoumission } from "../components/ResultatSoumission";
import { CODE_INITIAL } from "../config";
import { useAppel } from "../hooks/useAppel";
import type { ExercicePublic, Recommandation, ReferentielPublic, ResultatInteraction } from "../types/api";

/** Données nécessaires à l'écran : recommandation, exercice recommandé (s'il y en a un) et référentiel. */
interface DonneesExercice {
  recommandation: Recommandation;
  exercice: ExercicePublic | null;
  referentiel: ReferentielPublic;
}

/** Charge la recommandation puis l'exercice qu'elle désigne ; le référentiel est chargé en parallèle. */
async function chargerExercice(apprenantId: string): Promise<DonneesExercice> {
  const [recommandation, referentiel] = await Promise.all([lireRecommandation(apprenantId), lireReferentiel()]);
  const exercice = recommandation.exercice_id ? await lireExercice(recommandation.exercice_id) : null;
  return { recommandation, exercice, referentiel };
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

  if (chargement) return <Chargement texte="Le tuteur choisit votre prochain exercice…" />;
  if (erreur || !donnees) return <MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />;

  const { recommandation, exercice, referentiel } = donnees;
  const nomCompetence = (id: string) => referentiel.competences.find((c) => c.id === id)?.nom ?? id;

  async function soumettre(): Promise<void> {
    if (!exercice) return;
    setEnvoi(true);
    setErreurEnvoi(null);
    try {
      setResultat(await soumettreReponse({ apprenant_id: apprenantId, exercice_id: exercice.id, code, requete_id: requeteId }));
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
    setTour((n) => n + 1);
  }

  if (!exercice) {
    return <CarteJustification recommandation={recommandation} nomCompetence={nomCompetence} />;
  }

  return (
    <div className="exercice">
      <section className="carte">
        <p className="surtitre">
          {exercice.competence} · {nomCompetence(exercice.competence)} — difficulté {exercice.difficulte} / 3
        </p>
        <h2>Exercice {exercice.id}</h2>
        <p className="enonce">{exercice.enonce}</p>
      </section>

      <EditeurCode valeur={code} surChangement={setCode} lectureSeule={envoi} />

      <div className="actions">
        <button type="button" onClick={soumettre} disabled={envoi || code.trim() === ""}>
          {envoi ? "Correction en cours…" : "Soumettre"}
        </button>
        {resultat && (
          <button type="button" className="secondaire" onClick={exerciceSuivant}>
            Exercice suivant
          </button>
        )}
      </div>

      {erreurEnvoi && <MessageErreur message={erreurEnvoi} />}
      {resultat && <ResultatSoumission resultat={resultat} seuil={referentiel.seuil_maitrise} />}
      <CarteJustification recommandation={recommandation} nomCompetence={nomCompetence} />
    </div>
  );
}
