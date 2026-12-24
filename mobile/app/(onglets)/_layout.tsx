/**
 * Onglets de l'application connectée (MOBILE-2, 24/12/2026) : Accueil, Exercice, Progression, Profil, comme le menu du
 * web ; le bouton « Assistant » de la barre de titre ouvre l'aide (app/assistant.tsx) depuis chaque onglet, comme
 * l'assistant flottant du web ; à côté, le bouton du thème clair ou sombre (THEME-2). Sans session, retour à la connexion. L'onglet choisi en dernier est partagé
 * (session/onglet.tsx) : l'exercice n'est joint aux questions que depuis l'onglet Exercice.
 */
import { Redirect, router } from "expo-router";
import { Tabs } from "expo-router/js-tabs";
import { useState } from "react";
import { Pressable, Text, View } from "react-native";

import type { NomIcone } from "../../../frontend/src/icones/traces";
import { BOUTON_OUVRIR_ASSISTANT } from "../../../frontend/src/textes/aide";
import { BoutonTheme } from "../../src/composants/BoutonTheme";
import { Icone } from "../../src/composants/Icone";
import { ContexteOnglet } from "../../src/session/onglet";
import { useSession } from "../../src/session/session";
import { ONGLETS } from "../../src/textes/mobile";
import { useCouleurs } from "../../src/theme/couleurs";

const ICONES: Record<keyof typeof ONGLETS, NomIcone> = { accueil: "accueil", exercice: "code", progression: "carte", profil: "profil" };

export default function Onglets() {
  const c = useCouleurs();
  const { session } = useSession();
  const [onglet, setOnglet] = useState<string | null>(null);
  if (!session) return <Redirect href="/connexion" />;
  const assistant = () => (
    <View style={{ flexDirection: "row", alignItems: "center", gap: 8, marginRight: 16 }}>
      <BoutonTheme />
      <Pressable accessibilityRole="button" onPress={() => router.push("/assistant")} hitSlop={8}
                 style={{ flexDirection: "row", alignItems: "center", gap: 6 }}>
        <Icone nom="aide" couleur={c.violetFonce} taille={20} />
        <Text style={{ color: c.violetFonce, fontWeight: "700" }}>{BOUTON_OUVRIR_ASSISTANT}</Text>
      </Pressable>
    </View>
  );
  return (
    <ContexteOnglet.Provider value={onglet}>
    <Tabs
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
