/**
 * « Pourquoi cet exercice ? » sur téléphone (MOBILE-2, 24/12/2026) : note du tuteur (phrases de
 * frontend/src/justification/motivation.ts, partagé) et détail repliable (compétence, difficulté, prérequis,
 * facteurs du score) ; contexte d'un détour ou d'un exercice similaire ; prérequis proposés pour un objectif.
 * Mêmes textes et mêmes règles que le web (frontend/src/components : CarteJustification, ContexteExercice,
 * PrerequisProposes). Les estimations affichées sont celles de GET /etat quand elles sont connues.
 */
import { type ReactNode, useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";

import { decimal, LIBELLES_ARC, pourcentage } from "../../../../frontend/src/format";
import { motivation } from "../../../../frontend/src/justification/motivation";
import { BOUTON_RETOUR_TUTEUR, TEXTE_SIMILAIRE, TITRE_SIMILAIRE } from "../../../../frontend/src/textes/correction";
import * as E from "../../../../frontend/src/textes/exercice";
import { RESUME_DETAIL, TITRE_POURQUOI } from "../../../../frontend/src/textes/motivation";
import type { PrerequisPropose, Recommandation } from "../../../../frontend/src/types/api";
import { useCouleurs } from "../../theme/couleurs";
import { Bouton, Carte, Pastille, Texte } from "../base";

type Nom = (id: string) => string;

interface ProprietesJustification {
  recommandation: Recommandation;
  nomCompetence: Nom;
  maitrisesExactes?: Record<string, number>;
  preambule?: string;
  action?: ReactNode;
}

/** Note du tuteur et détail du choix. */
export function CarteJustification({ recommandation, nomCompetence, maitrisesExactes, preambule, action }: ProprietesJustification) {
  const c = useCouleurs();
  const [detail, setDetail] = useState(false);
  const j = recommandation.justification;
  const lire = (competence: string, arrondie: number): number => maitrisesExactes?.[competence] ?? arrondie;

  if (recommandation.statut !== "ok") {
    const messages = {
      termine: E.STATUT_TERMINE,
      objectif_atteint: E.STATUT_OBJECTIF_ATTEINT.replace("{o}", recommandation.objectif ?? ""),
      aucun_candidat: E.STATUT_AUCUN_CANDIDAT,
    };
    return (
      <Carte titre={E.TITRE_RECOMMANDATION} accent={c.lavandePale}>
        {preambule && <Texte doux>{preambule}</Texte>}
        <Texte>{messages[recommandation.statut]}</Texte>
      </Carte>
    );
  }

  const motif = motivation(recommandation, nomCompetence, maitrisesExactes);
  const lignes: string[] = [];
  if (j.competence) {
    lignes.push(`${E.DETAIL_COMPETENCE}${j.competence} · ${nomCompetence(j.competence)}${j.maitrise !== undefined ? `${E.DETAIL_CONNAISSANCE}${pourcentage(lire(j.competence, j.maitrise))}` : ""}`);
  }
  if (j.difficulte !== undefined) {
    lignes.push(`${E.DETAIL_DIFFICULTE}${j.difficulte}${j.difficulte_cible !== undefined ? E.DETAIL_DIFFICULTE_CIBLE.replace("{d}", String(j.difficulte_cible)) : ""}`);
  }
  if (j.prerequis && j.prerequis.length > 0) {
    lignes.push(E.DETAIL_PREREQUIS + j.prerequis.map((p) => `${p.source} (${LIBELLES_ARC[p.type]}, ${pourcentage(lire(p.source, p.maitrise))})`).join(", "));
  }
  if (j.score === undefined && j.besoin !== undefined) lignes.push(`${E.DETAIL_BESOIN}${decimal(j.besoin)}`);
  if (j.nb_candidats !== undefined) lignes.push(E.DETAIL_HASARD.replace("{n}", String(j.nb_candidats)));
  const facteurs = j.score !== undefined && j.besoin !== undefined && j.preparation !== undefined && j.diversite !== undefined
    ? [
        { ...E.FACTEURS.besoin, valeur: j.besoin },
        { ...E.FACTEURS.preparation, valeur: j.preparation },
        { ...E.FACTEURS.diversite, valeur: j.diversite },
        { nom: E.FACTEURS.score.nom, explication: recommandation.objectif ? E.FACTEURS.score.objectif : E.FACTEURS.score.sansObjectif, valeur: j.score },
      ]
    : [];

  return (
    <Carte titre={TITRE_POURQUOI} accent={c.lavandePale}>
      {preambule && <Texte doux>{preambule}</Texte>}
      {motif.accroche && <Texte gras>{motif.accroche}</Texte>}
      {motif.phrases.map((phrase) => <Texte key={phrase}>{phrase}</Texte>)}
      <Pressable accessibilityRole="button" accessibilityState={{ expanded: detail }} onPress={() => setDetail((d) => !d)}>
        <Text style={{ color: c.violetFonce, fontWeight: "700", fontSize: 15 }}>
          {detail ? "▾" : "▸"} {RESUME_DETAIL} <Text style={{ color: c.encreDouce, fontWeight: "400" }}>{E.PREFIXE_POLITIQUE} {recommandation.politique}</Text>
        </Text>
      </Pressable>
      {detail && (
        <View style={styles.detail}>
          {lignes.map((l) => <Texte key={l} doux>• {l}</Texte>)}
          {facteurs.map((f, i) => (
            <View key={f.nom} style={[styles.facteur, { backgroundColor: i === facteurs.length - 1 ? c.violetPale : c.papierFonce }]}>
              <Text style={[styles.valeur, { color: c.encre }]}>{i === facteurs.length - 1 ? "= " : i > 0 ? "× " : ""}{decimal(f.valeur)}</Text>
              <View style={styles.flexible}>
                <Texte gras>{f.nom}</Texte>
                <Texte doux>{f.explication}</Texte>
              </View>
            </View>
          ))}
        </View>
      )}
      {action}
    </Carte>
  );
}

interface ProprietesContexte {
  similaire: boolean;
  detour: PrerequisPropose | null;
  objectif: string | null;
  recommandation: Recommandation;
  nomCompetence: Nom;
  maitrisesExactes: Record<string, number>;
  surRetour: () => void;
}

/** Exercice similaire (après une correction), détour par un prérequis, ou justification du tuteur. */
export function ContexteExercice({ similaire, detour, objectif, recommandation, nomCompetence, maitrisesExactes, surRetour }: ProprietesContexte) {
  if (similaire) {
    return (
      <Carte titre={TITRE_SIMILAIRE}>
        <Texte>{TEXTE_SIMILAIRE}</Texte>
        <Bouton titre={BOUTON_RETOUR_TUTEUR} surAppui={surRetour} secondaire />
      </Carte>
    );
  }
  if (detour && objectif) {
    return (
      <Carte titre={E.TITRE_DETOUR}>
        <Texte>
          {E.TEXTE_DETOUR_DEBUT}
          <Text style={{ fontWeight: "700" }}>{detour.competence} · {nomCompetence(detour.competence)}</Text>
          {E.TEXTE_DETOUR_FIN.replace("{o}", `${objectif} · ${nomCompetence(objectif)}`)}
        </Texte>
        <Bouton titre={E.BOUTON_REVENIR_OBJECTIF} surAppui={surRetour} secondaire />
      </Carte>
    );
  }
  return <CarteJustification recommandation={recommandation} nomCompetence={nomCompetence} maitrisesExactes={maitrisesExactes} />;
}

interface ProprietesPrerequis {
  prerequis: PrerequisPropose[];
  objectif: string;
  nomCompetence: Nom;
  maitrisesExactes: Record<string, number>;
  surDetour: (prerequis: PrerequisPropose) => void;
}

/** Prérequis à consolider avant l'objectif, chacun avec « Faire cet exercice ». */
export function PrerequisProposes({ prerequis, objectif, nomCompetence, maitrisesExactes, surDetour }: ProprietesPrerequis) {
  if (prerequis.length === 0) return null;
  return (
    <Carte titre={E.TITRE_PREREQUIS}>
      <Texte doux>{E.TEXTE_PREREQUIS.replace("{o}", objectif)}</Texte>
      {prerequis.map((p) => (
        <View key={p.competence} style={styles.prerequis}>
          <View style={styles.ligne}>
            <Pastille texte={p.competence} />
            <View style={styles.flexible}>
              <Texte gras>{nomCompetence(p.competence)}</Texte>
              <Texte doux>{pourcentage(maitrisesExactes[p.competence] ?? p.maitrise)} · {p.direct ? E.PREREQUIS_DIRECT : E.PREREQUIS_AMONT}</Texte>
            </View>
          </View>
          <Bouton titre={E.BOUTON_FAIRE_EXERCICE} surAppui={() => surDetour(p)} secondaire />
        </View>
      ))}
    </Carte>
  );
}

const styles = StyleSheet.create({
  detail: { gap: 8 },
  facteur: { flexDirection: "row", gap: 12, borderRadius: 12, padding: 10, alignItems: "center" },
  valeur: { fontSize: 18, fontWeight: "700", minWidth: 64 },
  flexible: { flex: 1 },
  ligne: { flexDirection: "row", gap: 10, alignItems: "center" },
  prerequis: { gap: 8, paddingTop: 4 },
});
