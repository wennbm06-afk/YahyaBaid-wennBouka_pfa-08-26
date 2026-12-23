/**
 * Écran « exercice recommandé » : énoncé et note du tuteur à gauche, éditeur, « Soumettre » et résultat à droite.
 *
 * Parcours : POST /recommandations (exercice choisi par le tuteur, enregistré une fois par émission, B3 du
 * 17/12/2026 ; GET jusque-là) -> GET /exercices/{id} (énoncé,
 * sans tests) -> POST /interactions (correction avec isolation par processus et mise à jour de la maîtrise) -> « Exercice suivant ».
 * Avec un objectif (journal du 13/12/2026) : la recommandation porte sur la compétence choisie et le tuteur
 * propose des prérequis à consolider. « Faire cet exercice » ouvre un détour par l'exercice d'un prérequis
 * (lu par l'aperçu : la recommandation de l'objectif, déjà enregistrée, ne l'est pas une deuxième fois), puis
 * « Revenir à l'objectif » relance la recommandation.
 * Incident de correction (B2, 16/12/2026) : la réponse n'est pas jugée, l'estimation ne bouge pas ; la clé de
 * requête est gardée pour renvoyer la même réponse (rejeu contrôlé), et renouvelée si le code a changé.
 * Aide (RAG-7, 20/12/2026) : panneau sous la note du tuteur, POST /aide ; sans effet sur la progression.
 * UI-4 (22/12/2026) : l'aide passe dans l'assistant flottant (tous les écrans) ; cet écran lui déclare seulement
 * l'exercice ouvert (session/exerciceCourant.tsx), joint aux questions.
 * COURS-1 (22/12/2026) : chaque exercice est précédé du mini-cours de sa compétence (components/MiniCours.tsx),
 * « Passer » possible ; « Revoir le mini-cours » le rouvre.
 * CORR-1 (22/12/2026) : « Voir la correction » (components/PanneauCorrection.tsx) ; l'exercice n'est ensuite plus
 * compté et « Valider sur un exercice similaire » ouvre un autre exercice de la même compétence.
 * Jalons : étape 4 (journal du 11/12/2026) ; refonte « carnet de progression » (12/12/2026) ; objectif (13/12/2026).
 */
import { useMemo, useState } from "react";
import { Link } from "react-router";

import { soumettreReponse } from "../api/tuteur";
import { BandeauObjectif } from "../components/BandeauObjectif";
import { CarteJustification } from "../components/CarteJustification";
import { ContexteExercice } from "../components/ContexteExercice";
import { Difficulte } from "../components/Difficulte";
import { EditeurCode } from "../components/EditeurCode";
import { Chargement, MessageErreur } from "../components/Etat";
import { IncidentSoumission } from "../components/IncidentSoumission";
import { MiniCours } from "../components/MiniCours";
import { PanneauCorrection } from "../components/PanneauCorrection";
import { PrerequisProposes } from "../components/PrerequisProposes";
import { ResultatSoumission } from "../components/ResultatSoumission";
import { CODE_INITIAL } from "../config";
import { useAppel } from "../hooks/useAppel";
import { useDeclarerExercice } from "../session/exerciceCourant";
import { BOUTON_REVOIR } from "../textes/cours";
import type { CorrectionPublique, PrerequisPropose, ResultatInteraction } from "../types/api";
import { chargerExercice, estJugee } from "./donneesExercice";

interface ProprietesExercice {
  apprenantId: string;
  /** Objectif choisi par l'apprenant, ou null si le tuteur choisit. */
  objectif: string | null;
  /** Choisit un objectif (null : le tuteur choisit). */
  choisirObjectif: (competence: string | null) => void;
}

/** Écran d'exercice pour l'apprenant donné. */
export function Exercice({ apprenantId, objectif, choisirObjectif }: ProprietesExercice) {
  const [tour, setTour] = useState(0); // incrémenté par « Exercice suivant » : relance la recommandation
  const [detour, setDetour] = useState<PrerequisPropose | null>(null);
  const [similaire, setSimilaire] = useState<string | null>(null); // exercice similaire après une correction
  const [correction, setCorrection] = useState<CorrectionPublique | null>(null);
  // Un identifiant d'émission par recommandation voulue (apprenant, objectif, tour) : un appel refait pour la
  // même recommandation (double rendu, « Réessayer ») la retrouve au lieu d'en enregistrer une autre (B3).
  const emissionId = useMemo(() => crypto.randomUUID(), [apprenantId, objectif, tour]);
  const { chargement, donnees, erreur, relancer } = useAppel(
    () => chargerExercice(apprenantId, objectif, detour?.exercice_id ?? similaire, emissionId),
    [apprenantId, objectif, tour, detour, similaire],
  );
  const [code, setCode] = useState(CODE_INITIAL);
  const [envoi, setEnvoi] = useState(false);
  const [resultat, setResultat] = useState<ResultatInteraction | null>(null);
  const [erreurEnvoi, setErreurEnvoi] = useState<string | null>(null);
  // Clé d'idempotence de la soumission en cours : gardée si l'envoi échoue, pour qu'une nouvelle tentative
  // ne soit pas comptée deux fois par le backend ; renouvelée après une réponse reçue.
  const [requeteId, setRequeteId] = useState(() => crypto.randomUUID());
  // Code de la soumission qui a fini en incident (B2) : seul ce code peut être renvoyé sous la même clé.
  const [codeIncident, setCodeIncident] = useState<string | null>(null);
  // Maîtrise de la compétence avant la dernière soumission, et après (null : pas encore de soumission sur
  // cet exercice ; on part alors de la valeur de la justification). Sert à animer « avant -> après ».
  const [maitriseAvant, setMaitriseAvant] = useState<number | null>(null);
  const [maitriseCourante, setMaitriseCourante] = useState<number | null>(null);
  // Exercice affiché, déclaré à l'assistant flottant (appel avant tout retour anticipé : règle des hooks).
  useDeclarerExercice(donnees?.exercice?.id ?? null);
  // Exercice dont le mini-cours a été vu ou passé : tant que ce n'est pas l'exercice affiché, le cours le précède.
  const [coursVuPour, setCoursVuPour] = useState<string | null>(null);

  if (chargement) return <Chargement texte="Le tuteur choisit votre prochain défi…" />;
  if (erreur || !donnees) return <MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />;

  const { recommandation, exercice, referentiel, etat, correctionsVues } = donnees;
  const nomCompetence = (id: string) => referentiel.competences.find((c) => c.id === id)?.nom ?? id;

  /** Remet l'éditeur et le résultat à zéro avant d'afficher un autre exercice. */
  function nouvelExercice(): void {
    setResultat(null);
    setErreurEnvoi(null);
    setCode(CODE_INITIAL);
    setMaitriseAvant(null);
    setMaitriseCourante(null);
    setCodeIncident(null);
    setCorrection(null);
    setRequeteId(crypto.randomUUID());
  }

  function exerciceSuivant(): void {
    nouvelExercice();
    setDetour(null);
    setSimilaire(null);
    setTour((n) => n + 1);
  }

  function allerSimilaire(id: string): void {
    nouvelExercice();
    setDetour(null);
    setSimilaire(id);
  }

  function faireDetour(prerequis: PrerequisPropose): void {
    nouvelExercice();
    setDetour(prerequis);
  }

  const bandeau = <BandeauObjectif objectif={objectif} nomCompetence={nomCompetence} laisserLeTuteur={() => choisirObjectif(null)} />;
  const prerequis = objectif && !detour && (
    <PrerequisProposes
      prerequis={recommandation.prerequis_proposes}
      objectif={objectif}
      nomCompetence={nomCompetence}
      maitrisesExactes={etat.maitrise}
      surDetour={faireDetour}
    />
  );

  if (!exercice) {
    return (
      <>
        {bandeau}
        <div className="exercice exercice--vide">
          {recommandation.statut === "objectif_atteint" && objectif ? (
            <section className="carte objectif-atteint">
              <h3 className="carte__titre">Objectif atteint</h3>
              <p>
                <strong>{objectif} · {nomCompetence(objectif)}</strong> est maîtrisée selon le tuteur. Bravo ! Quelle est la suite ?
              </p>
              <div className="objectif-atteint__actions">
                <Link className="bouton" to="/progression">
                  Choisir un nouvel objectif
                </Link>
                <button type="button" className="secondaire" onClick={() => choisirObjectif(null)}>
                  Laisser le tuteur choisir
                </button>
              </div>
            </section>
          ) : (
            <CarteJustification recommandation={recommandation} nomCompetence={nomCompetence} maitrisesExactes={etat.maitrise} />
          )}
          {prerequis}
        </div>
      </>
    );
  }

  // Maîtrise connue avant la prochaine soumission : la dernière reçue, sinon celle de l'état, sinon celle de la
  // justification (si elle porte sur la compétence de l'exercice), sinon L0.
  const j = recommandation.justification;
  // Correction vue (maintenant ou avant) : l'exercice n'est plus compté, « Soumettre » disparaît (CORR-1).
  const dejaVue = correctionsVues.includes(exercice.id);
  const nonCompte = correction !== null || dejaVue;
  const maitriseDepart =
    maitriseCourante ?? etat.maitrise[exercice.competence] ?? (j.competence === exercice.competence ? j.maitrise : undefined) ?? referentiel.maitrise_initiale;

  async function soumettre(codeEnvoye: string = code): Promise<void> {
    if (!exercice) return;
    setEnvoi(true);
    setErreurEnvoi(null);
    // Après un incident, la même clé ne vaut que pour le même code : un code modifié est une nouvelle requête.
    const id = codeIncident !== null && codeEnvoye !== codeIncident ? crypto.randomUUID() : requeteId;
    try {
      const reponse = await soumettreReponse({ apprenant_id: apprenantId, exercice_id: exercice.id, code: codeEnvoye, requete_id: id });
      setResultat(reponse);
      if (estJugee(reponse)) {
        setMaitriseAvant(maitriseDepart);
        setMaitriseCourante(reponse.maitrise.l_prior_suivant);
        setCodeIncident(null);
        setRequeteId(crypto.randomUUID());
      } else {
        setCodeIncident(codeEnvoye);
        setRequeteId(id);
      }
    } catch (e) {
      setErreurEnvoi(e instanceof Error ? e.message : String(e));
    } finally {
      setEnvoi(false);
    }
  }

  if (coursVuPour !== exercice.id) {
    const id = exercice.id;
    return (
      <>
        {bandeau}
        <MiniCours competence={exercice.competence} surTerminer={() => setCoursVuPour(id)} />
      </>
    );
  }

  return (
    <>
      {bandeau}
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
            <button type="button" className="secondaire defi__revoir" onClick={() => setCoursVuPour(null)}>
              {BOUTON_REVOIR}
            </button>
          </section>
          <ContexteExercice
            similaire={similaire !== null}
            detour={detour}
            objectif={objectif}
            recommandation={recommandation}
            nomCompetence={nomCompetence}
            maitrisesExactes={etat.maitrise}
            surRetour={exerciceSuivant}
          />
          {prerequis}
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
                  {detour ? "Revenir à l'objectif" : "Exercice suivant"}
                </button>
              )}
              {!nonCompte && (
                <button type="button" onClick={() => soumettre()} disabled={envoi || code.trim() === ""}>
                  {envoi ? "Correction en cours…" : "Soumettre"}
                </button>
              )}
            </div>
          </section>

          <PanneauCorrection
            key={exercice.id}
            apprenantId={apprenantId}
            exerciceId={exercice.id}
            code={code}
            correction={correction}
            dejaVue={dejaVue}
            surCorrection={setCorrection}
            surSimilaire={allerSimilaire}
            surSuivant={exerciceSuivant}
          />

          {erreurEnvoi && <MessageErreur message={erreurEnvoi} />}
          {resultat && !estJugee(resultat) && resultat.incident && (resultat.verdict === "erreur_correcteur" || resultat.verdict === "incident_technique") && (
            <IncidentSoumission
              key={resultat.incident.incident_id}
              verdict={resultat.verdict}
              incident={resultat.incident}
              renvoyer={codeIncident !== null ? () => soumettre(codeIncident) : undefined}
              envoi={envoi}
            />
          )}
          {resultat && estJugee(resultat) && maitriseAvant !== null && (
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
    </>
  );
}
