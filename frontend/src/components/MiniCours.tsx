/**
 * Composant MiniCours : charge le mini-cours d'une compétence (GET /cours/{id}) et le montre avant l'exercice
 * (COURS-1, 22/12/2026, demande du binôme : « toujours avant l'exercice », avec « Passer »).
 *
 * Si le tutoriel ne couvre pas la compétence (étapes vides), l'exercice s'affiche aussitôt. Si l'appel échoue,
 * le mini-cours ne bloque pas : un message propose de passer à l'exercice. Regarder le cours ne change rien à la
 * progression (la route ne lit ni n'écrit l'état de l'apprenant).
 */
import { useEffect } from "react";

import { lireCours } from "../api/tuteur";
import { useAppel } from "../hooks/useAppel";
import { BOUTON_PASSER, CHARGEMENT_COURS, ERREUR_COURS } from "../textes/cours";
import { Chargement } from "./Etat";
import { LecteurCours } from "./LecteurCours";

interface ProprietesMiniCours {
  competence: string;
  surTerminer: () => void;
}

export function MiniCours({ competence, surTerminer }: ProprietesMiniCours) {
  const { chargement, donnees, erreur } = useAppel(() => lireCours(competence), [competence]);
  const vide = donnees !== null && donnees.etapes.length === 0;

  useEffect(() => {
    if (vide) surTerminer();
  }, [vide, surTerminer]);

  if (chargement) return <Chargement texte={CHARGEMENT_COURS} />;
  if (erreur || !donnees) {
    return (
      <section className="carte cours cours--erreur" role="alert">
        <p>{ERREUR_COURS}</p>
        <button type="button" onClick={surTerminer}>
          {BOUTON_PASSER}
        </button>
      </section>
    );
  }
  if (vide) return null;
  return <LecteurCours cours={donnees} surTerminer={surTerminer} />;
}
