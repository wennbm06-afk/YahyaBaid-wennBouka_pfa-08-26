/**
 * Onglets de l'application connectée (MOBILE-2, 24/12/2026) : Accueil, Exercice, Progression, Profil, comme le menu du
 * web ; le bouton « Assistant » de la barre de titre ouvre l'aide (app/assistant.tsx) depuis chaque onglet, comme
 * l'assistant flottant du web ; à côté, le bouton du thème clair ou sombre (THEME-2). Sans session, retour à la connexion. L'onglet choisi en dernier est partagé
 * (session/onglet.tsx) : l'exercice n'est joint aux questions que depuis l'onglet Exercice. Épinglé (ASSIST-2),
 * l'assistant s'affiche entre l'onglet et la barre des onglets (composants/AssistantEpingle.tsx), et le bouton
 * « Assistant » l'ouvre ou le ferme là au lieu de l'ouvrir par-dessus ; le clavier le pousse vers le haut.
 */
import { Redirect, router } from "expo-router";
import { Tabs } from "expo-router/js-tabs";
import { useState } from "react";
import { BottomTabBar } from "expo-router/build/react-navigation/bottom-tabs/index";
import { KeyboardAvoidingView, Platform, Pressable, Text, View } from "react-native";

import type { NomIcone } from "../../../frontend/src/icones/traces";
import { BOUTON_OUVRIR_ASSISTANT } from "../../../frontend/src/textes/aide";
import { AssistantEpingle } from "../../src/composants/AssistantEpingle";
import { BoutonTheme } from "../../src/composants/BoutonTheme";
import { Icone } from "../../src/composants/Icone";
import { useAssistant } from "../../src/session/assistant";
import { ContexteOnglet } from "../../src/session/onglet";
import { useSession } from "../../src/session/session";
import { ONGLETS } from "../../src/textes/mobile";
import { useCouleurs } from "../../src/theme/couleurs";

const ICONES: Record<keyof typeof ONGLETS, NomIcone> = { accueil: "accueil", exercice: "code", progression: "carte", profil: "profil" };

export default function Onglets() {
  const c = useCouleurs();
  const { session } = useSession();
  const [onglet, setOnglet] = useState<string | null>(null);
  const { epingle, ouvert, changerOuvert } = useAssistant();
  if (!session) return <Redirect href="/connexion" />;
  const assistant = () => (
    <View style={{ flexDirection: "row", alignItems: "center", gap: 8, marginRight: 16 }}>
      <BoutonTheme />
      <Pressable accessibilityRole="button" onPress={() => (epingle ? changerOuvert(!ouvert) : router.push("/assistant"))} hitSlop={8}
                 style={{ flexDirection: "row", alignItems: "center", gap: 6 }}>
        <Icone nom="aide" couleur={c.violetFonce} taille={20} />
        <Text style={{ color: c.violetFonce, fontWeight: "700" }}>{BOUTON_OUVRIR_ASSISTANT}</Text>
      </Pressable>
    </View>
  );
  return (
    <ContexteOnglet.Provider value={onglet}>
    <Tabs
      tabBar={(props) => (
        <KeyboardAvoidingView behavior={Platform.OS === "ios" ? "padding" : undefined}>
          <AssistantEpingle />
          <BottomTabBar {...props} />
        </KeyboardAvoidingView>
      )}
      screenListeners={({ route }) => ({ focus: () => setOnglet(route.name) })}
      screenOptions={{
        headerStyle: { backgroundColor: c.papier },
        headerTintColor: c.encre,
        headerShadowVisible: false,
        headerRight: assistant,
        tabBarActiveTintColor: c.violetFonce,
        tabBarInactiveTintColor: c.encreDouce,
        tabBarStyle: { backgroundColor: c.carte, borderTopColor: c.trait },
        sceneStyle: { backgroundColor: c.papier },
      }}
    >
      {(Object.keys(ONGLETS) as (keyof typeof ONGLETS)[]).map((nom) => (
        <Tabs.Screen key={nom} name={nom} options={{
          title: ONGLETS[nom].titre,
          tabBarLabel: ONGLETS[nom].onglet,
          tabBarIcon: ({ color, size }) => <Icone nom={ICONES[nom]} couleur={color} taille={size} />,
        }} />
      ))}
    </Tabs>
    </ContexteOnglet.Provider>
  );
}
