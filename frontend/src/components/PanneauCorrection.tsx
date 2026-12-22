/**
 * Composant PanneauCorrection : « Voir la correction », puis la correction et la suite (CORR-1, 22/12/2026).
 *
 * Règle du binôme : la correction est toujours proposée, mais l'exercice n'est alors plus compté comme réussi ;
 * l'apprenant valide sur un exercice similaire. Une confirmation le dit avant d'ouvrir la correction. Ensuite :
 * la solution de référence, « Essayer mon code (non compté) » (POST /essais, rien n'est enregistré) et
 * « Valider sur un exercice similaire ». Le serveur fait respecter la règle (POST /interactions : 409).
 * Textes : textes/correction.ts.
 */
import { useState } from "react";

import { essayerCode, voirCorrection } from "../api/tuteur";
import {
  AUCUN_SIMILAIRE,
  BOUTON_ANNULER,
  BOUTON_CONFIRMER,
  BOUTON_ESSAI_EN_COURS,
  BOUTON_ESSAYER,
  BOUTON_SIMILAIRE,
  BOUTON_SUIVANT,
  BOUTON_VOIR_CORRECTION,
  CHARGEMENT_CORRECTION,
  ESSAI_FAUX,
  ESSAI_INCIDENT,
  ESSAI_JUSTE,
  ESSAI_TEMPS,
  TEXTE_CONFIRMATION,
  TEXTE_CORRECTION,
  TEXTE_DEJA_VUE,
  TITRE_CONFIRMATION,
  TITRE_CORRECTION,
} from "../textes/correction";
import type { CorrectionPublique, ResultatEssai } from "../types/api";
import { MessageErreur } from "./Etat";

interface ProprietesPanneauCorrection {
  apprenantId: string;
  exerciceId: string;
  /** Code de l'éditeur, essayé sans être compté. */
  code: string;
  /** Correction ouverte (null : pas encore vue sur cet écran). */
  correction: CorrectionPublique | null;
  /** Vrai si l'apprenant avait déjà vu cette correction avant (exercice recommandé de nouveau). */
  dejaVue: boolean;
  surCorrection: (c: CorrectionPublique) => void;
  surSimilaire: (exerciceId: string) => void;
  surSuivant: () => void;
}

function messageEssai(r: ResultatEssai): string {
  if (r.correct) return ESSAI_JUSTE;
  if (r.verdict === "temps_depasse") return ESSAI_TEMPS;
  if (r.correct === null) return ESSAI_INCIDENT;
  return ESSAI_FAUX;
}

export function PanneauCorrection(p: ProprietesPanneauCorrection) {
  const [confirmation, setConfirmation] = useState(false);
  const [envoi, setEnvoi] = useState(false);
  const [erreur, setErreur] = useState<string | null>(null);
  const [essai, setEssai] = useState<ResultatEssai | null>(null);

  async function ouvrir(): Promise<void> {
    setEnvoi(true);
    setErreur(null);
    try {
      p.surCorrection(await voirCorrection(p.apprenantId, p.exerciceId));
      setConfirmation(false);
    } catch (e) {
      setErreur(e instanceof Error ? e.message : String(e));
    } finally {
      setEnvoi(false);
    }
  }

  async function essayer(): Promise<void> {
    setEnvoi(true);
    setErreur(null);
    try {
      setEssai(await essayerCode(p.apprenantId, p.exerciceId, p.code));
    } catch (e) {
      setErreur(e instanceof Error ? e.message : String(e));
    } finally {
      setEnvoi(false);
    }
  }

  if (!p.correction) {
    if (p.dejaVue) {
      // Exercice déjà corrigé recommandé de nouveau : on rouvre la correction sans redemander confirmation.
      return (
        <section className="carte correction">
          <p>{TEXTE_DEJA_VUE}</p>
          <button type="button" onClick={ouvrir} disabled={envoi}>
            {envoi ? CHARGEMENT_CORRECTION : BOUTON_VOIR_CORRECTION}
          </button>
          {erreur && <MessageErreur message={erreur} />}
        </section>
      );
    }
    return (
      <div className="correction__demande">
        {confirmation ? (
          <section className="carte correction correction--confirmation" role="dialog" aria-labelledby="titre-confirmation">
            <h3 id="titre-confirmation" className="carte__titre">
              {TITRE_CONFIRMATION}
            </h3>
            <p>{TEXTE_CONFIRMATION}</p>
            <div className="actions actions--gauche">
              <button type="button" onClick={ouvrir} disabled={envoi}>
                {envoi ? CHARGEMENT_CORRECTION : BOUTON_CONFIRMER}
              </button>
              <button type="button" className="secondaire" onClick={() => setConfirmation(false)} disabled={envoi}>
                {BOUTON_ANNULER}
              </button>
            </div>
          </section>
        ) : (
          <button type="button" className="secondaire correction__bouton" onClick={() => setConfirmation(true)}>
            {BOUTON_VOIR_CORRECTION}
          </button>
        )}
        {erreur && <MessageErreur message={erreur} />}
      </div>
    );
  }

  const similaire = p.correction.exercice_similaire;
  return (
    <section className="carte correction" aria-labelledby="titre-correction">
      <h3 id="titre-correction" className="carte__titre">
        {TITRE_CORRECTION}
      </h3>
      <p>{TEXTE_CORRECTION}</p>
      <pre className="correction__code">
        <code>{p.correction.solution}</code>
      </pre>
      {essai && (
        <p className={essai.correct ? "succes-champ" : "erreur-champ"} role="status">
          {messageEssai(essai)}
        </p>
      )}
      {erreur && <MessageErreur message={erreur} />}
      {!similaire && <p className="note">{AUCUN_SIMILAIRE}</p>}
      <div className="actions actions--gauche">
        <button type="button" className="secondaire" onClick={essayer} disabled={envoi || p.code.trim() === ""}>
          {envoi ? BOUTON_ESSAI_EN_COURS : BOUTON_ESSAYER}
        </button>
        {similaire ? (
          <button type="button" onClick={() => p.surSimilaire(similaire)}>
            {BOUTON_SIMILAIRE}
          </button>
        ) : (
          <button type="button" onClick={p.surSuivant}>
            {BOUTON_SUIVANT}
          </button>
        )}
      </div>
    </section>
  );
}
