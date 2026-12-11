/**
 * Hook useAppel : lance un appel à l'API au montage (ou quand ses dépendances changent) et expose
 * chargement, données, erreur et une fonction pour relancer.
 *
 * Pourquoi un hook : les trois écrans chargent des données de la même façon ; l'indicateur « annule »
 * empêche d'afficher la réponse d'un appel devenu obsolète (changement d'écran ou d'apprenant entre-temps).
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import { type DependencyList, useCallback, useEffect, useState } from "react";

/** État d'un appel : en cours, réussi (donnees) ou échoué (erreur, message lisible). */
export interface EtatAppel<T> {
  chargement: boolean;
  donnees: T | null;
  erreur: string | null;
  relancer: () => void;
}

/**
 * @param appel fonction qui renvoie la promesse à attendre (un appel de api/tuteur.ts).
 * @param dependances valeurs dont le changement relance l'appel (comme pour useEffect).
 */
export function useAppel<T>(appel: () => Promise<T>, dependances: DependencyList): EtatAppel<T> {
  const [chargement, setChargement] = useState(true);
  const [donnees, setDonnees] = useState<T | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);
  const [essai, setEssai] = useState(0);

  // appel est recréé à chaque rendu par l'appelant : on ne le mémorise que sur ses dépendances déclarées,
  // sinon l'effet ci-dessous se relancerait à chaque rendu (boucle d'appels).
  const appelMemo = useCallback(appel, dependances);

  useEffect(() => {
    let annule = false;
    setChargement(true);
    setErreur(null);
    appelMemo()
      .then((resultat) => {
        if (!annule) setDonnees(resultat);
      })
      .catch((e: unknown) => {
        if (!annule) setErreur(e instanceof Error ? e.message : String(e));
      })
      .finally(() => {
        if (!annule) setChargement(false);
      });
    return () => {
      annule = true;
    };
  }, [appelMemo, essai]);

  const relancer = useCallback(() => setEssai((n) => n + 1), []);
  return { chargement, donnees, erreur, relancer };
}
