/**
 * Assistant du téléphone (MOBILE-3, 24/12/2026) : ouvert par-dessus les onglets (bouton « Assistant » de la barre de
 * titre), comme l'assistant flottant du web. Même parcours que frontend/src/components/PanneauAide.tsx : question
 * libre, POST /aide avec le niveau fixe NIVEAU_AIDE, l'exercice ouvert s'il y en a un (onglet Exercice) ; réponse
 * mise en forme, toujours avec ses sources. L'aide ne touche pas à la progression : aucune estimation BKT modifiée,
 * aucun code envoyé ni exécuté.
 */
import { Redirect } from "expo-router";
import { useState } from "react";
import { StyleSheet, Text, TextInput, View } from "react-native";

import { lireReference } from "../../frontend/src/aide/miseEnForme";
import { demanderAide } from "../../frontend/src/api/tuteur";
import { useExerciceCourant } from "../../frontend/src/session/exerciceCourant";
import * as A from "../../frontend/src/textes/aide";
import type { ReponseAide } from "../../frontend/src/types/api";
import { Bouton, Carte, Ecran, MessageErreur, Texte } from "../src/composants/base";
import { ReponseMiseEnForme } from "../src/composants/MiseEnForme";
import { LONGUEUR_MAX_QUESTION, NIVEAU_AIDE } from "../src/config";
import { useSession } from "../src/session/session";
import { RAYONS, useCouleurs } from "../src/theme/couleurs";

export default function Assistant() {
  const { session } = useSession();
  if (!session) return <Redirect href="/connexion" />;
  return <PanneauAide apprenantId={session.pseudonyme} />;
}

function PanneauAide({ apprenantId }: { apprenantId: string }) {
  const c = useCouleurs();
  const exerciceId = useExerciceCourant();
  const [question, setQuestion] = useState("");
  const [envoi, setEnvoi] = useState(false);
  const [reponse, setReponse] = useState<ReponseAide | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);

  async function envoyer(): Promise<void> {
    if (question.trim() === "") return;
    setEnvoi(true);
    setErreur(null);
    try {
      setReponse(await demanderAide({ apprenant_id: apprenantId, question: question.trim(), niveau_aide: NIVEAU_AIDE, exercice_id: exerciceId }));
    } catch (e) {
      setReponse(null);
      setErreur(e instanceof Error ? e.message : String(e));
    } finally {
      setEnvoi(false);
    }
  }

  return (
    <Ecran>
      <Texte doux>{A.INTRODUCTION_AIDE}</Texte>
      <Texte doux>{exerciceId ? `${A.CONTEXTE_EXERCICE} ${exerciceId}.` : A.CONTEXTE_AUCUN}</Texte>
      <View style={styles.formulaire}>
        <Text style={{ color: c.encre, fontWeight: "700", fontSize: 15 }}>{A.ETIQUETTE_QUESTION}</Text>
        <TextInput
          accessibilityLabel={A.ETIQUETTE_QUESTION}
          value={question}
          onChangeText={setQuestion}
          placeholder={A.EXEMPLE_QUESTION}
          placeholderTextColor={c.encreDouce}
          maxLength={LONGUEUR_MAX_QUESTION}
          multiline
          editable={!envoi}
          textAlignVertical="top"
          style={[styles.question, { color: c.encre, borderColor: c.trait, backgroundColor: c.carte }]}
        />
        <Bouton titre={envoi ? A.BOUTON_AIDE_EN_COURS : A.BOUTON_AIDE} surAppui={() => void envoyer()} inactif={envoi || question.trim() === ""} />
      </View>
      {erreur && <MessageErreur message={erreur} />}
      {reponse && (
        <Carte accent={reponse.abstention ? c.mielPale : c.lavandePale}>
          <View accessibilityLiveRegion="polite"><ReponseMiseEnForme texte={reponse.reponse} /></View>
          {reponse.citations.length > 0 && (
            <>
              <Text style={{ color: c.encre, fontWeight: "700", fontSize: 16 }}>{A.TITRE_SOURCES}</Text>
              {reponse.citations.map((k) => {
                const { fichier, section } = lireReference(k.passage_id);
                return (
                  <View key={k.passage_id} style={[styles.citation, { backgroundColor: c.papierFonce }]}>
                    <Texte gras>{A.NOMS_DOCUMENTS[k.document] ?? k.document} {k.version}</Texte>
                    <Texte doux>{fichier} {A.PREFIXE_SECTION} {section}</Texte>
                  </View>
                );
              })}
            </>
          )}
          <Texte doux>{A.AVERTISSEMENT_AIDE}</Texte>
        </Carte>
      )}
    </Ecran>
  );
}

const styles = StyleSheet.create({
  formulaire: { gap: 8 },
  question: { borderWidth: 1, borderRadius: RAYONS.petit, padding: 12, minHeight: 90, fontSize: 16 },
  citation: { borderRadius: 10, padding: 10, gap: 2 },
});
