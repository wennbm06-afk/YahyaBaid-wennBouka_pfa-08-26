/**
 * Contenu de l'assistant du téléphone (MOBILE-3, puis ASSIST-2, 25/12/2026) : même parcours que
 * frontend/src/components/PanneauAide.tsx : question libre, POST /aide avec le niveau fixe NIVEAU_AIDE, l'exercice
 * ouvert s'il y en a un (onglet Exercice) ; réponse mise en forme, toujours avec ses sources. Affiché par l'écran
 * ouvert par-dessus les onglets (app/assistant.tsx) et par le panneau épinglé (AssistantEpingle.tsx) ; l'état est
 * partagé (session/assistant.tsx). Aucune estimation BKT modifiée, aucun code envoyé ni exécuté.
 */
import { StyleSheet, Text, TextInput, View } from "react-native";

import { lireReference } from "../../../frontend/src/aide/miseEnForme";
import { useExerciceCourant } from "../../../frontend/src/session/exerciceCourant";
import * as A from "../../../frontend/src/textes/aide";
import { LONGUEUR_MAX_QUESTION } from "../config";
import { useAssistant } from "../session/assistant";
import { RAYONS, useCouleurs } from "../theme/couleurs";
import { Bouton, Carte, MessageErreur, Texte } from "./base";
import { ReponseMiseEnForme } from "./MiseEnForme";

export function PanneauAide({ apprenantId, compact = false }: { apprenantId: string; compact?: boolean }) {
  const c = useCouleurs();
  const exerciceId = useExerciceCourant();
  const { question, changerQuestion, envoi, reponse, erreur, envoyer } = useAssistant();
  const vide = question.trim() === "";

  return (
    <View style={styles.colonne}>
      {!compact && <Texte doux>{A.INTRODUCTION_AIDE}</Texte>}
      <Texte doux>{exerciceId ? `${A.CONTEXTE_EXERCICE} ${exerciceId}.` : A.CONTEXTE_AUCUN}</Texte>
      <View style={styles.formulaire}>
        <Text style={{ color: c.encre, fontWeight: "700", fontSize: 15 }}>{A.ETIQUETTE_QUESTION}</Text>
        <TextInput
          accessibilityLabel={A.ETIQUETTE_QUESTION}
          value={question}
          onChangeText={changerQuestion}
          placeholder={A.EXEMPLE_QUESTION}
          placeholderTextColor={c.encreDouce}
          maxLength={LONGUEUR_MAX_QUESTION}
          multiline
          editable={!envoi}
          textAlignVertical="top"
          style={[styles.question, compact && styles.questionCompacte, { color: c.encre, borderColor: c.trait, backgroundColor: c.carte }]}
        />
        <Bouton titre={envoi ? A.BOUTON_AIDE_EN_COURS : A.BOUTON_AIDE} surAppui={() => void envoyer(apprenantId, exerciceId)} inactif={envoi || vide} />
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
    </View>
  );
}

const styles = StyleSheet.create({
  colonne: { gap: 16 },
  formulaire: { gap: 8 },
  question: { borderWidth: 1, borderRadius: RAYONS.petit, padding: 12, minHeight: 90, fontSize: 16 },
  questionCompacte: { minHeight: 56 },
  citation: { borderRadius: 10, padding: 10, gap: 2 },
});
