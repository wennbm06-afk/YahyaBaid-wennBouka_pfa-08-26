/**
 * « Voir la correction » sur téléphone (MOBILE-2, 24/12/2026) : même parcours que le web (frontend/src/components/
 * PanneauCorrection.tsx) : confirmation, POST /corrections (seule route qui renvoie une solution, et l'exercice n'est
 * plus compté), « Essayer mon code (non compté) » (POST /essais), puis exercice similaire ou suivant.
 */
import { useState } from "react";

import { essayerCode, voirCorrection } from "../../../../frontend/src/api/tuteur";
import { messageEssai } from "../../../../frontend/src/correction/essai";
import * as C from "../../../../frontend/src/textes/correction";
import type { CorrectionPublique, ResultatEssai } from "../../../../frontend/src/types/api";
import { useCouleurs } from "../../theme/couleurs";
import { Bouton, Carte, MessageErreur, Texte } from "../base";
import { BlocCode } from "../MiseEnForme";

interface Props {
  apprenantId: string;
  exerciceId: string;
  code: string;
  correction: CorrectionPublique | null;
  dejaVue: boolean;
  surCorrection: (c: CorrectionPublique) => void;
  surSimilaire: (exerciceId: string) => void;
  surSuivant: () => void;
}

export function PanneauCorrection(p: Props) {
  const c = useCouleurs();
  const [confirmation, setConfirmation] = useState(false);
  const [envoi, setEnvoi] = useState(false);
  const [erreur, setErreur] = useState<string | null>(null);
  const [essai, setEssai] = useState<ResultatEssai | null>(null);

  async function agir(action: () => Promise<void>): Promise<void> {
    setEnvoi(true);
    setErreur(null);
    try {
      await action();
    } catch (e) {
      setErreur(e instanceof Error ? e.message : String(e));
    } finally {
      setEnvoi(false);
    }
  }
  const ouvrir = () => agir(async () => {
    p.surCorrection(await voirCorrection(p.apprenantId, p.exerciceId));
    setConfirmation(false);
  });
  const essayer = () => agir(async () => setEssai(await essayerCode(p.apprenantId, p.exerciceId, p.code)));

  if (!p.correction) {
    if (p.dejaVue) {
      return (
        <Carte>
          <Texte>{C.TEXTE_DEJA_VUE}</Texte>
          <Bouton titre={envoi ? C.CHARGEMENT_CORRECTION : C.BOUTON_VOIR_CORRECTION} surAppui={() => void ouvrir()} inactif={envoi} />
          {erreur && <MessageErreur message={erreur} />}
        </Carte>
      );
    }
    if (!confirmation) return <Bouton titre={C.BOUTON_VOIR_CORRECTION} surAppui={() => setConfirmation(true)} secondaire />;
    return (
      <Carte titre={C.TITRE_CONFIRMATION} accent={c.miel}>
        <Texte>{C.TEXTE_CONFIRMATION}</Texte>
        <Bouton titre={envoi ? C.CHARGEMENT_CORRECTION : C.BOUTON_CONFIRMER} surAppui={() => void ouvrir()} inactif={envoi} />
        <Bouton titre={C.BOUTON_ANNULER} surAppui={() => setConfirmation(false)} inactif={envoi} secondaire />
        {erreur && <MessageErreur message={erreur} />}
      </Carte>
    );
  }

  const similaire = p.correction.exercice_similaire;
  return (
    <Carte titre={C.TITRE_CORRECTION}>
      <Texte>{C.TEXTE_CORRECTION}</Texte>
      <BlocCode texte={p.correction.solution} />
      {essai && <Texte gras>{messageEssai(essai)}</Texte>}
      {erreur && <MessageErreur message={erreur} />}
      {!similaire && <Texte doux>{C.AUCUN_SIMILAIRE}</Texte>}
      <Bouton titre={envoi ? C.BOUTON_ESSAI_EN_COURS : C.BOUTON_ESSAYER} surAppui={() => void essayer()} inactif={envoi || p.code.trim() === ""} secondaire />
      {similaire ? (
        <Bouton titre={C.BOUTON_SIMILAIRE} surAppui={() => p.surSimilaire(similaire)} />
      ) : (
        <Bouton titre={C.BOUTON_SUIVANT} surAppui={p.surSuivant} />
      )}
    </Carte>
  );
}
