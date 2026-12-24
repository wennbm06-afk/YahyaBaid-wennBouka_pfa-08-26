/**
 * Composants de base de l'application mobile (MOBILE-1, 24/12/2026) : écran défilant, carte, bouton, chargement et
 * message d'erreur ; mêmes formes que les classes « carte », « bouton », « secondaire » du web.
 */
import type { ReactNode } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { BOUTON_REESSAYER } from "../textes/mobile";
import { POLICE_TITRE, RAYONS, useCouleurs } from "../theme/couleurs";

/** Écran défilant, marges de sécurité du téléphone comprises. */
export function Ecran({ children }: { children: ReactNode }) {
  const c = useCouleurs();
  const marges = useSafeAreaInsets();
  return (
    <ScrollView style={{ backgroundColor: c.papier }} contentContainerStyle={[styles.ecran, { paddingBottom: 24 + marges.bottom }]}
                keyboardShouldPersistTaps="handled">
      {children}
    </ScrollView>
  );
}

/** Carte blanche bordée, avec un titre facultatif. */
export function Carte({ titre, children, accent }: { titre?: string; children: ReactNode; accent?: string }) {
  const c = useCouleurs();
  return (
    <View style={[styles.carte, { backgroundColor: c.carte, borderColor: accent ?? c.trait }]}>
      {titre && <Text style={[styles.titreCarte, { color: c.encre }]}>{titre}</Text>}
      {children}
    </View>
  );
}

/** Texte courant (couleur du thème) ; « doux » pour les notes. */
export function Texte({ children, doux, gras }: { children: ReactNode; doux?: boolean; gras?: boolean }) {
  const c = useCouleurs();
  return <Text style={[styles.texte, { color: doux ? c.encreDouce : c.encre }, gras && styles.gras]}>{children}</Text>;
}

interface ProprietesBouton {
  titre: string;
  surAppui: () => void;
  secondaire?: boolean;
  inactif?: boolean;
}

/** Bouton principal (violet) ou secondaire (bordé). */
export function Bouton({ titre, surAppui, secondaire, inactif }: ProprietesBouton) {
  const c = useCouleurs();
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ disabled: !!inactif }}
      disabled={inactif}
      onPress={surAppui}
      style={({ pressed }) => [
        styles.bouton,
        secondaire ? { borderColor: c.violet, backgroundColor: "transparent" } : { borderColor: c.violet, backgroundColor: c.violet },
        (pressed || inactif) && { opacity: 0.6 },
      ]}
    >
      <Text style={[styles.texteBouton, { color: secondaire ? c.violetFonce : c.surViolet }]}>{titre}</Text>
    </Pressable>
  );
}

export function Chargement({ texte }: { texte: string }) {
  const c = useCouleurs();
  return (
    <View style={styles.chargement}>
      <ActivityIndicator color={c.violet} />
      <Text style={{ color: c.encreDouce }}>{texte}</Text>
    </View>
  );
}

export function MessageErreur({ message, relancer }: { message: string; relancer?: () => void }) {
  const c = useCouleurs();
  return (
    <Carte accent={c.violetPale}>
      <Text accessibilityRole="alert" style={[styles.texte, { color: c.violetFonce }, styles.gras]}>{message}</Text>
      {relancer && <Bouton titre={BOUTON_REESSAYER} surAppui={relancer} secondaire />}
    </Carte>
  );
}

const styles = StyleSheet.create({
  ecran: { padding: 18, gap: 16 },
  carte: { borderWidth: 1, borderRadius: RAYONS.carte, padding: 18, gap: 10 },
  titreCarte: { fontSize: 20, fontFamily: POLICE_TITRE },
  texte: { fontSize: 16, lineHeight: 23 },
  gras: { fontWeight: "700" },
  bouton: { borderWidth: 2, borderRadius: RAYONS.petit, paddingVertical: 12, paddingHorizontal: 18, alignItems: "center" },
  texteBouton: { fontSize: 16, fontWeight: "700" },
  chargement: { flexDirection: "row", gap: 10, alignItems: "center", padding: 18 },
});
