/**
 * Éditeur de code du téléphone (MOBILE-2, 24/12/2026) : zone de texte à chasse fixe, sans correction automatique ni
 * majuscule, avec une rangée de touches rapides (TOUCHES_RAPIDES : indentation et signes de Python) et
 * l'indentation reprise après un retour à la ligne (editeur/saisie.ts, testé). Pas de coloration syntaxique (le web
 * en a une) : limite connue, notée dans mobile/README.md.
 */
import { type ComponentRef, useRef, useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";

import { INDENTATION, TOUCHE_INDENTATION, TOUCHES_RAPIDES } from "../config";
import { indenterApresRetour, inserer } from "../editeur/saisie";
import { LIBELLE_TOUCHE_INDENTATION } from "../textes/mobile";
import { POLICE_CODE, RAYONS, useCouleurs } from "../theme/couleurs";

interface Props {
  valeur: string;
  surChangement: (code: string) => void;
  lectureSeule: boolean;
  libelle: string;
}

export function EditeurCode({ valeur, surChangement, lectureSeule, libelle }: Props) {
  const c = useCouleurs();
  const champ = useRef<ComponentRef<typeof TextInput>>(null);
  const [selection, setSelection] = useState({ start: valeur.length, end: valeur.length });
  // Sélection imposée après une insertion par programme (touche rapide, indentation), puis rendue au clavier.
  const [imposee, setImposee] = useState<{ start: number; end: number } | undefined>(undefined);

  function appliquer(texte: string, curseur: number): void {
    surChangement(texte);
    setSelection({ start: curseur, end: curseur });
    setImposee({ start: curseur, end: curseur });
  }

  function surTexte(nouveau: string): void {
    const indente = indenterApresRetour(valeur, nouveau, INDENTATION);
    if (indente) appliquer(indente.texte, indente.curseur);
    else {
      setImposee(undefined);
      surChangement(nouveau);
    }
  }

  function touche(t: string): void {
    const r = inserer(valeur, selection.start, selection.end, t === TOUCHE_INDENTATION ? INDENTATION : t);
    appliquer(r.texte, r.curseur);
    champ.current?.focus();
  }

  return (
    <View style={styles.cadre}>
      <TextInput
        ref={champ}
        accessibilityLabel={libelle}
        value={valeur}
        onChangeText={surTexte}
        selection={imposee}
        onSelectionChange={(e) => {
          setSelection(e.nativeEvent.selection);
          setImposee(undefined);
        }}
        editable={!lectureSeule}
        multiline
        autoCapitalize="none"
        autoCorrect={false}
        spellCheck={false}
        autoComplete="off"
        keyboardType="ascii-capable"
        textAlignVertical="top"
        scrollEnabled={false}
        style={[styles.zone, { color: c.encre, backgroundColor: c.papierFonce, borderColor: c.trait }]}
      />
      <ScrollView horizontal keyboardShouldPersistTaps="always" showsHorizontalScrollIndicator={false} contentContainerStyle={styles.touches}>
        {TOUCHES_RAPIDES.map((t) => (
          <Pressable key={t} accessibilityRole="button" accessibilityLabel={t === TOUCHE_INDENTATION ? LIBELLE_TOUCHE_INDENTATION : t} disabled={lectureSeule}
                     onPress={() => touche(t)} style={({ pressed }) => [styles.touche, { borderColor: c.trait, backgroundColor: pressed ? c.violetPale : c.carte }]}>
            <Text style={[styles.texteTouche, { color: c.encre }]}>{t}</Text>
          </Pressable>
        ))}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  cadre: { gap: 8 },
  zone: { fontFamily: POLICE_CODE, fontSize: 15, lineHeight: 22, minHeight: 200, borderWidth: 1, borderRadius: RAYONS.petit, padding: 12 },
  touches: { gap: 6, paddingVertical: 2 },
  touche: { minWidth: 40, height: 40, borderWidth: 1, borderRadius: 10, alignItems: "center", justifyContent: "center", paddingHorizontal: 10 },
  texteTouche: { fontFamily: POLICE_CODE, fontSize: 17, fontWeight: "700" },
});
