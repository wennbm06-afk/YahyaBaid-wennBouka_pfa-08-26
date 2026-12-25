/**
 * Écran d'exercice du téléphone (MOBILE-2, 24/12/2026) : même parcours et mêmes règles que le web
 * (frontend/src/pages/Exercice.tsx), en une colonne : bandeau de l'objectif, mini-cours, énoncé, note du tuteur,
 * éditeur et « Soumettre », correction, résultat.
 *
 * POST /recommandations (un identifiant d'émission par recommandation voulue : un appel refait la retrouve au lieu
 * d'en enregistrer une autre, B3) -> GET /exercices/{id} (énoncé, sans tests) -> POST /interactions (correction
 * avec isolation par processus, estimation BKT mise à jour). Clé d'idempotence gardée si l'envoi échoue ; après un
 * incident (B2), la même clé ne vaut que pour le même code. Détour par un prérequis, exercice similaire après une
 * correction (CORR-1) : comme sur le web. Données chargées par frontend/src/pages/donneesExercice.ts (partagé).
 * L'onglet reste monté quand on en change : le code tapé est gardé ; l'exercice n'est déclaré à l'assistant que
 * tant que l'onglet Exercice est le dernier choisi (session/onglet.tsx).
 */
import { useMemo, useState } from "react";

import { soumettreReponse } from "../../../frontend/src/api/tuteur";
import { useAppel } from "../../../frontend/src/hooks/useAppel";
import { chargerExercice, estJugee } from "../../../frontend/src/pages/donneesExercice";
import { useDeclarerExercice } from "../../../frontend/src/session/exerciceCourant";
import * as E from "../../../frontend/src/textes/exercice";
import type { CorrectionPublique, PrerequisPropose, ResultatInteraction } from "../../../frontend/src/types/api";
import { Chargement, Ecran, MessageErreur } from "../../src/composants/base";
import { PanneauCorrection } from "../../src/composants/exercice/Correction";
import { BandeauObjectif, EnonceExercice, ObjectifAtteint, PosteTravail } from "../../src/composants/exercice/Enonce";
import { CarteJustification, ContexteExercice, PrerequisProposes } from "../../src/composants/exercice/Justification";
import { CompetenceTerminee, IncidentSoumission, ResultatSoumission } from "../../src/composants/exercice/Resultats";
import { MiniCours } from "../../src/composants/LecteurCours";
import { CODE_INITIAL } from "../../src/config";
import { identifiantAleatoire } from "../../src/outils/identifiant";
import { useObjectifCourant } from "../../src/session/objectif";
import { useOngletCourant } from "../../src/session/onglet";
import { useSession } from "../../src/session/session";

export default function EcranExercice() {
  const { session } = useSession();
  if (!session) return null; // la disposition des onglets renvoie déjà à la connexion
  return <Exercice apprenantId={session.pseudonyme} />;
}

function Exercice({ apprenantId }: { apprenantId: string }) {
  const [objectif, choisirObjectif] = useObjectifCourant();
  const affiche = useOngletCourant() === "exercice";
  const [tour, setTour] = useState(0);
  const [detour, setDetour] = useState<PrerequisPropose | null>(null);
  const [similaire, setSimilaire] = useState<string | null>(null);
  const [correction, setCorrection] = useState<CorrectionPublique | null>(null);
  // Un identifiant d'émission par recommandation voulue (apprenant, objectif, tour), comme le web (B3).
  const emissionId = useMemo(() => identifiantAleatoire(), [apprenantId, objectif, tour]);
  const { chargement, donnees, erreur, relancer } = useAppel(
    () => chargerExercice(apprenantId, objectif, detour?.exercice_id ?? similaire, emissionId),
    [apprenantId, objectif, tour, detour, similaire],
  );
  const [code, setCode] = useState(CODE_INITIAL);
  const [envoi, setEnvoi] = useState(false);
  const [resultat, setResultat] = useState<ResultatInteraction | null>(null);
  const [erreurEnvoi, setErreurEnvoi] = useState<string | null>(null);
  const [requeteId, setRequeteId] = useState(() => identifiantAleatoire());
  const [codeIncident, setCodeIncident] = useState<string | null>(null);
  const [maitriseAvant, setMaitriseAvant] = useState<number | null>(null);
  const [maitriseCourante, setMaitriseCourante] = useState<number | null>(null);
  const [coursVuPour, setCoursVuPour] = useState<string | null>(null);
  useDeclarerExercice(affiche ? donnees?.exercice?.id ?? null : null);

  if (chargement) return <Ecran><Chargement texte={E.CHARGEMENT_EXERCICE} /></Ecran>;
  if (erreur || !donnees) return <Ecran><MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} /></Ecran>;

  const { recommandation, exercice, referentiel, etat, correctionsVues } = donnees;
  const nomCompetence = (id: string) => referentiel.competences.find((k) => k.id === id)?.nom ?? id;

  function nouvelExercice(): void {
    setResultat(null);
    setErreurEnvoi(null);
    setCode(CODE_INITIAL);
    setMaitriseAvant(null);
    setMaitriseCourante(null);
    setCodeIncident(null);
    setCorrection(null);
    setRequeteId(identifiantAleatoire());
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
  function faireDetour(p: PrerequisPropose): void {
    nouvelExercice();
    setDetour(p);
  }

  const laisser = () => choisirObjectif(null);
  const bandeau = <BandeauObjectif objectif={objectif} nomCompetence={nomCompetence} laisserLeTuteur={laisser} />;
  const prerequis = objectif && !detour ? (
    <PrerequisProposes prerequis={recommandation.prerequis_proposes} objectif={objectif} nomCompetence={nomCompetence}
                       maitrisesExactes={etat.maitrise} surDetour={faireDetour} />
  ) : null;

  if (!exercice) {
    return (
      <Ecran>
        {bandeau}
        {recommandation.statut === "objectif_atteint" && objectif ? (
          <ObjectifAtteint objectif={objectif} nomCompetence={nomCompetence} laisserLeTuteur={laisser} />
        ) : (
          <CarteJustification recommandation={recommandation} nomCompetence={nomCompetence} maitrisesExactes={etat.maitrise} />
        )}
        {prerequis}
      </Ecran>
    );
  }

  const j = recommandation.justification;
  const dejaVue = correctionsVues.includes(exercice.id);
  const nonCompte = correction !== null || dejaVue;
  const maitriseDepart =
    maitriseCourante ?? etat.maitrise[exercice.competence] ?? (j.competence === exercice.competence ? j.maitrise : undefined) ?? referentiel.maitrise_initiale;

  async function soumettre(codeEnvoye: string = code): Promise<void> {
    if (!exercice) return;
    setEnvoi(true);
    setErreurEnvoi(null);
    const id = codeIncident !== null && codeEnvoye !== codeIncident ? identifiantAleatoire() : requeteId;
    try {
      const reponse = await soumettreReponse({ apprenant_id: apprenantId, exercice_id: exercice.id, code: codeEnvoye, requete_id: id });
      setResultat(reponse);
      if (estJugee(reponse)) {
        setMaitriseAvant(maitriseDepart);
        setMaitriseCourante(reponse.maitrise.l_prior_suivant);
        setCodeIncident(null);
        setRequeteId(identifiantAleatoire());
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
      <Ecran>
        {bandeau}
        <MiniCours competence={exercice.competence} surTerminer={() => setCoursVuPour(id)} />
      </Ecran>
    );
  }

  return (
    <Ecran>
      {bandeau}
      <EnonceExercice exercice={exercice} nomCompetence={nomCompetence} revoirCours={() => setCoursVuPour(null)} />
      <PosteTravail code={code} surChangement={setCode} envoi={envoi} aResultat={resultat !== null} enDetour={detour !== null}
                    nonCompte={nonCompte} soumettre={() => void soumettre()} suivant={exerciceSuivant} />
      {erreurEnvoi && <MessageErreur message={erreurEnvoi} />}
      {resultat && !estJugee(resultat) && resultat.incident && (resultat.verdict === "erreur_correcteur" || resultat.verdict === "incident_technique") && (
        <IncidentSoumission key={resultat.incident.incident_id} verdict={resultat.verdict} incident={resultat.incident}
                            renvoyer={codeIncident !== null ? () => void soumettre(codeIncident) : undefined} envoi={envoi} />
      )}
      {resultat && estJugee(resultat) && maitriseAvant !== null && (
        <ResultatSoumission key={resultat.interaction_id} resultat={resultat} maitriseAvant={maitriseAvant}
                            seuil={referentiel.seuil_maitrise} nomCompetence={nomCompetence(resultat.maitrise.competence_id)} />
      )}
      {resultat && estJugee(resultat) && resultat.correct && (
        <CompetenceTerminee key={`terminee-${resultat.interaction_id}`} /* clé distincte de celle du résultat voisin */ apprenantId={apprenantId} competence={exercice.competence} nomCompetence={nomCompetence} />
      )}
      <PanneauCorrection key={exercice.id} apprenantId={apprenantId} exerciceId={exercice.id} code={code} correction={correction}
                         dejaVue={dejaVue} surCorrection={setCorrection} surSimilaire={allerSimilaire} surSuivant={exerciceSuivant} />
      <ContexteExercice similaire={similaire !== null} detour={detour} objectif={objectif} recommandation={recommandation}
                        nomCompetence={nomCompetence} maitrisesExactes={etat.maitrise} surRetour={exerciceSuivant} />
      {prerequis}
    </Ecran>
  );
}
