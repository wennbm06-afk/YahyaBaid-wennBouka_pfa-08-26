/**
 * Champ de saisie étiqueté (MOBILE-1, 24/12/2026 ; sorti de app/connexion.tsx à MOBILE-3 pour servir aussi au
 * changement de mot de passe du Profil) : sans majuscule ni correction automatique ; « secret » masque la saisie.
 */
import { StyleSheet, Text, TextInput, View } from "react-native";

import { RAYONS, useCouleurs } from "../theme/couleurs";

interface Props {
  etiquette: string;
  valeur: string;
  surChangement: (v: string) => void;
  secret?: boolean;
  aide?: string;
  exemple?: string;
  inactif?: boolean;
}

export function Champ(props: Props) {
  const c = useCouleurs();
  return (
    <View style={styles.champ}>
      <Text style={[styles.etiquette, { color: c.encre }]}>{props.etiquette}</Text>
      <TextInput
        value={props.valeur}
        onChangeText={props.surChangement}
        secureTextEntry={props.secret}
        placeholder={props.exemple}
        placeholderTextColor={c.encreDouce}
        autoCapitalize="none"
        autoCorrect={false}
        editable={!props.inactif}
        accessibilityLabel={props.etiquette}
        style={[styles.saisie, { color: c.encre, borderColor: c.trait, backgroundColor: c.papier }]}
      />
      {props.aide && <Text style={{ color: c.encreDouce, fontSize: 14 }}>{props.aide}</Text>}
    </View>
  );
}

const styles = StyleSheet.create({
  champ: { gap: 6 },
  etiquette: { fontSize: 15, fontWeight: "700" },
  saisie: { borderWidth: 1, borderRadius: RAYONS.petit, paddingHorizontal: 12, paddingVertical: 10, fontSize: 16 },
});
