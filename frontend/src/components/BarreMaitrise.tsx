/**
 * Composant BarreMaitrise : maîtrise estimée d'une compétence, en barre horizontale avec le seuil marqué.
 * Jalon : construction de l'application, étape 4 (journal du 11/12/2026).
 */
import { pourcentage } from "../format";

interface ProprietesBarreMaitrise {
  /** Libellé de la compétence (ex. « C05 · Conditions »). */
  libelle: string;
  /** Maîtrise estimée par BKT, entre 0 et 1. */
  valeur: number;
  /** Seuil de maîtrise renvoyé par l'API (GET /competences), entre 0 et 1. */
  seuil: number;
  /** Faux si la compétence n'a jamais été travaillée : la valeur affichée est alors L0, l'a priori. */
  observee: boolean;
}

/** Barre de maîtrise : remplie jusqu'à la valeur, trait vertical au seuil, mention si maîtrisée ou non travaillée. */
export function BarreMaitrise({ libelle, valeur, seuil, observee }: ProprietesBarreMaitrise) {
  const maitrisee = valeur >= seuil;
  const etat = !observee ? "non travaillée (valeur a priori)" : maitrisee ? "maîtrisée" : "en cours";
  return (
    <div className="barre-maitrise">
      <div className="barre-maitrise__entete">
        <span>{libelle}</span>
        <span className={`barre-maitrise__etat${maitrisee ? " barre-maitrise__etat--ok" : ""}`}>
          {pourcentage(valeur)} · {etat}
        </span>
      </div>
      <div
        className="barre-maitrise__piste"
        role="meter"
        aria-label={libelle}
        aria-valuemin={0}
        aria-valuemax={1}
        aria-valuenow={valeur}
      >
        <div
          className={`barre-maitrise__remplissage${observee ? "" : " barre-maitrise__remplissage--apriori"}`}
          style={{ width: pourcentage(valeur).replace(" ", "") }}
        />
        <div className="barre-maitrise__seuil" style={{ left: pourcentage(seuil).replace(" ", "") }} title={`Seuil ${pourcentage(seuil)}`} />
      </div>
    </div>
  );
}
