/**
 * Mise en forme des réponses de l'assistant et des sous-titres du cours (MOBILE-2, 24/12/2026) : même découpage que
 * le web (frontend/src/aide/miseEnForme.ts, partagé), rendu en composants React Native. Les blocs de code ont un
 * bouton « Copier » (expo-clipboard), comme sur le web.
 */
import * as Clipboard from "expo-clipboard";
import { useEffect, useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";

import { decouperEnLigne, decouperReponse, lireReference } from "../../../frontend/src/aide/miseEnForme";
import { BOUTON_COPIER, BOUTON_COPIE_FAIT, DUREE_COPIE_MS, PREFIXE_SECTION } from "../../../frontend/src/textes/aide";
import { POLICE_CODE, RAYONS, useCouleurs } from "../theme/couleurs";

/** Texte courant avec `code` et *accent* en ligne. */
export function TexteEnLigne({ texte, couleur }: { texte: string; couleur?: string }) {
  const c = useCouleurs();
  return (
    <Text style={[styles.texte, { color: couleur ?? c.encre }]}>
      {decouperEnLigne(texte).map((m, i) =>
        m.genre === "code" ? (
          <Text key={i} style={[styles.codeEnLigne, { backgroundColor: c.papierFonce }]}>{m.texte}</Text>
        ) : m.genre === "accent" ? (
          <Text key={i} style={styles.accent}>{m.texte}</Text>
        ) : (
          m.texte
        ),
      )}
    </Text>
  );
}

/** Bloc de code défilant horizontalement, avec « Copier ». */
export function BlocCode({ texte }: { texte: string }) {
  const c = useCouleurs();
  const [copie, setCopie] = useState(false);
  useEffect(() => {
    if (!copie) return undefined;
    const minuterie = setTimeout(() => setCopie(false), DUREE_COPIE_MS);
    return () => clearTimeout(minuterie);
  }, [copie]);
  return (
    <View style={[styles.bloc, { backgroundColor: c.papierFonce, borderColor: c.trait }]}>
      <Pressable accessibilityRole="button" onPress={() => void Clipboard.setStringAsync(texte).then(() => setCopie(true))}
                 style={[styles.copier, { borderColor: c.trait }]} hitSlop={6}>
        <Text style={{ color: c.violetFonce, fontWeight: "700", fontSize: 13 }}>{copie ? BOUTON_COPIE_FAIT : BOUTON_COPIER}</Text>
      </Pressable>
      <ScrollView horizontal>
        <Text selectable style={[styles.code, { color: c.encre }]}>{texte}</Text>
      </ScrollView>
    </View>
  );
}

/** Réponse de l'assistant : sections, paragraphes, listes et blocs de code. */
export function ReponseMiseEnForme({ texte }: { texte: string }) {
  const c = useCouleurs();
  return (
    <View style={styles.reponse}>
      {decouperReponse(texte).map((bloc, i) => {
        switch (bloc.genre) {
          case "section": {
            const { section } = lireReference(bloc.reference);
            return (
              <Text key={i} style={[styles.section, { color: c.encre }]}>
                {bloc.titre}
                {section ? <Text style={{ color: c.encreDouce, fontWeight: "400" }}>{`  ${PREFIXE_SECTION} ${section}`}</Text> : null}
              </Text>
            );
          }
          case "code":
            return <BlocCode key={i} texte={bloc.texte} />;
          case "liste":
            return (
              <View key={i} style={styles.liste}>
                {bloc.elements.map((e, j) => (
                  <View key={j} style={styles.element}>
                    <Text style={{ color: c.violet, fontSize: 16 }}>•</Text>
                    <View style={styles.flexible}><TexteEnLigne texte={e} /></View>
                  </View>
                ))}
              </View>
            );
          default:
            return <TexteEnLigne key={i} texte={bloc.texte} />;
        }
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  texte: { fontSize: 16, lineHeight: 23 },
  codeEnLigne: { fontFamily: POLICE_CODE, fontSize: 14 },
  accent: { fontStyle: "italic" },
  bloc: { borderWidth: 1, borderRadius: RAYONS.petit, padding: 12, paddingTop: 34 },
  copier: { position: "absolute", top: 6, right: 8, borderWidth: 1, borderRadius: 8, paddingHorizontal: 8, paddingVertical: 3, zIndex: 1 },
  code: { fontFamily: POLICE_CODE, fontSize: 14, lineHeight: 20 },
  reponse: { gap: 10 },
  section: { fontSize: 17, fontWeight: "700" },
  liste: { gap: 4 },
  element: { flexDirection: "row", gap: 8 },
  flexible: { flex: 1 },
});
