/**
 * Composant BarreMaitrise : connaissance estimée d'une compétence (BKT), en barre horizontale avec le seuil de
 * décision marqué, et décision du tuteur.
 * La décision vient de l'API (GET /etat, declarees_maitrisees) : elle n'est plus recalculée ici en comparant la
 * valeur au seuil (B1, 16/12/2026), car la règle du tuteur peut exiger plus que le seuil.
 * Jalons : construction de l'application, étape 4 (journal du 11/12/2026) ; B1 (16/12/2026).
 */
import { pourcentage } from "../format";
import * as T from "../textes/progression";

interface ProprietesBarreMaitrise {
  /** Libellé de la compétence (ex. « C05 · Conditions »). */
  libelle: string;
  /** Connaissance estimée par BKT, entre 0 et 1 (valeur exacte ; arrondie à l'affichage seulement). */
  valeur: number;
  /** Seuil de décision renvoyé par l'API (GET /competences), entre 0 et 1. */
  seuil: number;
  /** Faux si la compétence n'a jamais été travaillée : la valeur affichée est alors L0, l'a priori. */
  observee: boolean;
  /** Décision du tuteur (GET /etat). */
  declaree: boolean;
}

/** Barre : remplie jusqu'à l'estimation, trait vertical au seuil, mention de la décision ou « non travaillée ». */
export function BarreMaitrise({ libelle, valeur, seuil, observee, declaree }: ProprietesBarreMaitrise) {
  const etat = !observee ? T.BARRE_NON_TRAVAILLEE : declaree ? T.BARRE_DECLAREE : T.BARRE_EN_COURS;
  return (
    <div className="barre-maitrise">
      <div className="barre-maitrise__entete">
        <span>{libelle}</span>
        <span className={`barre-maitrise__etat${declaree ? " barre-maitrise__etat--ok" : ""}`}>
          {T.BARRE_VALEUR.replace("{v}", pourcentage(valeur)).replace("{e}", etat)}
        </span>
      </div>
      <div
        className="barre-maitrise__piste"
        role="meter"
        aria-label={`${libelle} : connaissance estimée`}
        aria-valuemin={0}
        aria-valuemax={1}
        aria-valuenow={valeur}
      >
        <div
          className={`barre-maitrise__remplissage${observee ? "" : " barre-maitrise__remplissage--apriori"}`}
          style={{ width: `${valeur * 100}%` }}
        />
        <div className="barre-maitrise__seuil" style={{ left: `${seuil * 100}%` }} title={`Seuil de décision ${pourcentage(seuil)}`} />
      </div>
    </div>
  );
}
