/**
 * Composant PanneauAide : question libre, choix du niveau d'aide, réponse citée ou abstention (RAG-7, 20/12/2026).
 *
 * Parle au backend par POST /aide seulement (api/tuteur.ts). L'aide ne touche pas à la progression : aucune
 * estimation BKT n'est modifiée, aucun code n'est envoyé ni exécuté (seuls la question, le niveau, le pseudonyme et
 * l'exercice ouvert sont transmis). Les citations sont toujours affichées avec la réponse : l'élève voit d'où vient
 * chaque extrait. Textes dans textes/aide.ts. La réponse est mise en forme par ReponseMiseEnForme (22/12/2026).
 * UI-4 (22/12/2026) : affiché dans l'assistant flottant (AssistantFlottant), sur tous les écrans ; l'exercice est
 * facultatif (hors de l'écran d'exercice, aucun n'est transmis) et le titre peut être porté par le tiroir (integre). Remonté à chaque exercice (clé posée par l'écran d'exercice).
 */
import { type FormEvent, useState } from "react";

import { demanderAide } from "../api/tuteur";
import { LONGUEUR_MAX_QUESTION } from "../config";
import {
  AVERTISSEMENT_AIDE,
  BOUTON_AIDE,
  BOUTON_AIDE_EN_COURS,
  ETIQUETTE_QUESTION,
  EXEMPLE_QUESTION,
  INTRODUCTION_AIDE,
  NIVEAUX_AIDE,
  NOMS_DOCUMENTS,
  PREFIXE_SECTION,
  TITRE_AIDE,
  TITRE_SOURCES,
} from "../textes/aide";
import { lireReference } from "../aide/miseEnForme";
import type { NiveauAide, ReponseAide } from "../types/api";
import { MessageErreur } from "./Etat";
import { ReponseMiseEnForme } from "./ReponseMiseEnForme";

interface ProprietesPanneauAide {
  apprenantId: string;
  /** Exercice ouvert, transmis au backend (vérifié par l'API ; ne sert pas à la recherche au temps 1), ou null. */
  exerciceId: string | null;
  /** Vrai dans le tiroir de l'assistant : ni cadre ni titre propres (le tiroir les porte). */
  integre?: boolean;
}

/** Panneau d'aide de l'écran d'exercice. */
export function PanneauAide({ apprenantId, exerciceId, integre = false }: ProprietesPanneauAide) {
  const [question, setQuestion] = useState("");
  const [niveau, setNiveau] = useState<NiveauAide>(NIVEAUX_AIDE[0].niveau);
  const [envoi, setEnvoi] = useState(false);
  const [reponse, setReponse] = useState<ReponseAide | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);

  async function envoyer(evenement: FormEvent): Promise<void> {
    evenement.preventDefault();
    if (question.trim() === "") return;
    setEnvoi(true);
    setErreur(null);
    try {
      setReponse(await demanderAide({ apprenant_id: apprenantId, question: question.trim(), niveau_aide: niveau, exercice_id: exerciceId }));
    } catch (e) {
      setReponse(null);
      setErreur(e instanceof Error ? e.message : String(e));
    } finally {
      setEnvoi(false);
    }
  }

  return (
    <section className={integre ? "aide aide--integre" : "carte aide"} aria-labelledby={integre ? undefined : "aide-titre"}>
      {!integre && (
        <h3 className="carte__titre" id="aide-titre">
          {TITRE_AIDE}
        </h3>
      )}
      <p className="note">{INTRODUCTION_AIDE}</p>
      <form className="aide__formulaire" onSubmit={envoyer}>
        <label className="aide__etiquette" htmlFor="aide-question">
          {ETIQUETTE_QUESTION}
        </label>
        <textarea
          id="aide-question"
          className="aide__question"
          rows={2}
          maxLength={LONGUEUR_MAX_QUESTION}
          placeholder={EXEMPLE_QUESTION}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          disabled={envoi}
        />
        <fieldset className="aide__niveaux" disabled={envoi}>
          <legend className="aide__etiquette">Niveau d'aide</legend>
          {NIVEAUX_AIDE.map((n) => (
            <label key={n.niveau} className={`aide__niveau${niveau === n.niveau ? " aide__niveau--choisi" : ""}`} title={n.detail}>
              <input type="radio" name="niveau-aide" value={n.niveau} checked={niveau === n.niveau} onChange={() => setNiveau(n.niveau)} />
              {n.libelle}
            </label>
          ))}
        </fieldset>
        <button type="submit" disabled={envoi || question.trim() === ""}>
          {envoi ? BOUTON_AIDE_EN_COURS : BOUTON_AIDE}
        </button>
      </form>

      {erreur && <MessageErreur message={erreur} />}
      {reponse && (
        <div className={`aide__reponse${reponse.abstention ? " aide__reponse--abstention" : ""}`} aria-live="polite">
          <ReponseMiseEnForme texte={reponse.reponse} />
          {reponse.citations.length > 0 && (
            <>
              <h4 className="aide__sources">{TITRE_SOURCES}</h4>
              <ul className="aide__citations">
                {reponse.citations.map((c) => {
                  const { fichier, section } = lireReference(c.passage_id);
                  return (
                    <li key={c.passage_id} className="aide__citation" title={`${NOMS_DOCUMENTS[c.document] ?? c.document} ${c.version}`}>
                      <span className="aide__citation-document">{NOMS_DOCUMENTS[c.document] ?? c.document} {c.version}</span>
                      <span className="aide__citation-section">
                        {fichier} {PREFIXE_SECTION} {section}
                      </span>
                    </li>
                  );
                })}
              </ul>
            </>
          )}
          <p className="note">{AVERTISSEMENT_AIDE}</p>
        </div>
      )}
    </section>
  );
}
