/**
 * État de l'assistant du téléphone (ASSIST-2, 25/12/2026, demande du binôme : l'assistant doit pouvoir être épinglé
 * sur mobile, comme sur le web). Partagé entre l'écran par-dessus les onglets (app/assistant.tsx) et le panneau
 * épinglé en bas des onglets (composants/AssistantEpingle.tsx) : la question et la réponse citée restent quand on
 * épingle, détache, ferme ou rouvre l'assistant. Le choix « épinglé » est gardé dans le trousseau, sous la même clé
 * que le web (CLE_STOCKAGE_ASSISTANT_EPINGLE). Question et réponse sont effacées quand le compte connecté change
 * (déconnexion), comme sur le web où l'assistant disparaît avec la session. L'aide ne touche pas à la progression.
 */
import { createContext, type ReactNode, useCallback, useContext, useEffect, useMemo, useState } from "react";

import { demanderAide } from "../../../frontend/src/api/tuteur";
import type { ReponseAide } from "../../../frontend/src/types/api";
import { CLE_STOCKAGE_ASSISTANT_EPINGLE, NIVEAU_AIDE } from "../config";
import { useSession } from "./session";
import { trousseau } from "./trousseau";

export interface EtatAssistant {
  question: string;
  changerQuestion: (q: string) => void;
  envoi: boolean;
  reponse: ReponseAide | null;
  erreur: string | null;
  /** Envoie la question (POST /aide), avec l'exercice ouvert s'il y en a un. */
  envoyer: (apprenantId: string, exerciceId: string | null) => Promise<void>;
  /** Épinglé : l'assistant s'affiche en bas des onglets au lieu de s'ouvrir par-dessus. */
  epingle: boolean;
  changerEpingle: (valeur: boolean) => void;
  /** Panneau épinglé visible (fermé par ✕, rouvert par le bouton Assistant). */
  ouvert: boolean;
  changerOuvert: (valeur: boolean) => void;
}

const ContexteAssistant = createContext<EtatAssistant | null>(null);

function lireEpingle(): boolean {
  try {
    return trousseau.getItem(CLE_STOCKAGE_ASSISTANT_EPINGLE) === "oui";
  } catch {
    return false;
  }
}

export function FournisseurAssistant({ children }: { children: ReactNode }) {
  const [question, changerQuestion] = useState("");
  const [envoi, setEnvoi] = useState(false);
  const [reponse, setReponse] = useState<ReponseAide | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);
  const [epingle, setEpingle] = useState(lireEpingle);
  // Comme le web : épinglé au démarrage, l'assistant est ouvert.
  const [ouvert, changerOuvert] = useState(epingle);
  const { session } = useSession();
  const pseudonyme = session?.pseudonyme ?? null;

  // Autre compte (ou déconnexion) : rien de la conversation précédente ne reste affiché.
  useEffect(() => {
    changerQuestion("");
    setReponse(null);
    setErreur(null);
  }, [pseudonyme]);

  const envoyer = useCallback(async (apprenantId: string, exerciceId: string | null) => {
    const texte = question.trim();
    if (texte === "") return;
    setEnvoi(true);
    setErreur(null);
    try {
      setReponse(await demanderAide({ apprenant_id: apprenantId, question: texte, niveau_aide: NIVEAU_AIDE, exercice_id: exerciceId }));
    } catch (e) {
      setReponse(null);
      setErreur(e instanceof Error ? e.message : String(e));
    } finally {
      setEnvoi(false);
    }
  }, [question]);

  const changerEpingle = useCallback((valeur: boolean) => {
    setEpingle(valeur);
    changerOuvert(valeur);
    try {
      trousseau.setItem(CLE_STOCKAGE_ASSISTANT_EPINGLE, valeur ? "oui" : "non");
    } catch {
      // trousseau indisponible : le choix vaut jusqu'à la fermeture de l'application
    }
  }, []);

  const valeur = useMemo<EtatAssistant>(() => ({
    question, changerQuestion, envoi, reponse, erreur, envoyer, epingle, changerEpingle, ouvert, changerOuvert,
  }), [question, envoi, reponse, erreur, envoyer, epingle, changerEpingle, ouvert]);
  return <ContexteAssistant.Provider value={valeur}>{children}</ContexteAssistant.Provider>;
}

export function useAssistant(): EtatAssistant {
  const valeur = useContext(ContexteAssistant);
  if (!valeur) throw new Error("à utiliser sous FournisseurAssistant");
  return valeur;
}
