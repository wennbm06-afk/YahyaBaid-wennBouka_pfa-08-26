/**
 * Connexion et inscription sur mobile (MOBILE-1, 24/12/2026) : mêmes onglets, règles, messages et avertissement
 * (MDP-1) que le formulaire web (components/FormulaireCompte.tsx) ; règles partagées (frontend/src/session/compte.ts).
 * Un téléphone où aucune session n'a jamais été ouverte présente « Créer un compte » (ACCUEIL-1). Une session ouverte
 * mène à l'accueil.
 */
import { Redirect, useRouter } from "expo-router";
import { useState } from "react";
import { Pressable, StyleSheet, Text, TextInput, View } from "react-native";

import { connecter, inscrire } from "../../frontend/src/api/comptes";
import { modeAccueilParDefaut, noterSession } from "../../frontend/src/session/bienvenue";
import { controlerSaisie, messageErreurCompte, type ModeCompte } from "../../frontend/src/session/compte";
import * as T from "../../frontend/src/textes/compte";
import { Bouton, Carte, Ecran, Texte } from "../src/composants/base";
import { useSession } from "../src/session/session";
import { trousseau } from "../src/session/trousseau";
import { CHAPO_CONNEXION, TITRE_CONNEXION } from "../src/textes/mobile";
import { POLICE_TITRE, RAYONS, useCouleurs } from "../src/theme/couleurs";

function Champ(props: { etiquette: string; valeur: string; surChangement: (v: string) => void; secret?: boolean; aide?: string; exemple?: string }) {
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
        accessibilityLabel={props.etiquette}
        style={[styles.saisie, { color: c.encre, borderColor: c.trait, backgroundColor: c.papier }]}
      />
      {props.aide && <Text style={{ color: c.encreDouce, fontSize: 14 }}>{props.aide}</Text>}
    </View>
  );
}

export default function Connexion() {
  const c = useCouleurs();
  const routeur = useRouter();
  const { session, ouvrir, perdue } = useSession();
  const [mode, setMode] = useState<ModeCompte>(() => modeAccueilParDefaut(trousseau));
  const [pseudonyme, setPseudonyme] = useState("");
  const [motDePasse, setMotDePasse] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [envoi, setEnvoi] = useState(false);
  const [erreur, setErreur] = useState<string | null>(null);
  const inscription = mode === "inscription";

  if (session) return <Redirect href="/accueil" />;

  function changerMode(m: ModeCompte): void {
    setMode(m);
    setErreur(null);
    setConfirmation("");
  }

  async function valider(): Promise<void> {
    const probleme = controlerSaisie(mode, { pseudonyme, motDePasse, confirmation });
    if (probleme) {
      setErreur(probleme);
      return;
    }
    setEnvoi(true);
    setErreur(null);
    try {
      const nouvelle = await (inscription ? inscrire : connecter)(pseudonyme.trim(), motDePasse);
      noterSession(trousseau, nouvelle.pseudonyme, inscription);
      ouvrir(nouvelle);
      routeur.replace("/accueil");
    } catch (e) {
      setErreur(messageErreurCompte(e, mode));
    } finally {
      setEnvoi(false);
      setMotDePasse("");
      setConfirmation("");
    }
  }

  return (
    <Ecran>
      <View style={styles.entete}>
        <Text style={[styles.titre, { color: c.encre }]}>{TITRE_CONNEXION}</Text>
        <Texte doux>{CHAPO_CONNEXION}</Texte>
      </View>
      {perdue && <Carte accent={c.mielPale}><Texte>{T.SESSION_PERDUE}</Texte></Carte>}
      <Carte>
        <View style={[styles.onglets, { backgroundColor: c.papierFonce }]} accessibilityRole="tablist">
          {(["connexion", "inscription"] as const).map((m) => (
            <Pressable key={m} accessibilityRole="tab" accessibilityState={{ selected: mode === m }} onPress={() => changerMode(m)}
                       style={[styles.onglet, mode === m && { backgroundColor: c.carte }]}>
              <Text style={{ color: mode === m ? c.violetFonce : c.encreDouce, fontWeight: "700" }}>
                {m === "connexion" ? T.ONGLET_CONNEXION : T.ONGLET_INSCRIPTION}
              </Text>
            </Pressable>
          ))}
        </View>
        <Champ etiquette={T.ETIQUETTE_PSEUDONYME} valeur={pseudonyme} surChangement={setPseudonyme} exemple={T.EXEMPLE_PSEUDONYME}
               aide={inscription ? T.AIDE_PSEUDONYME : undefined} />
        <Champ etiquette={T.ETIQUETTE_MOT_DE_PASSE} valeur={motDePasse} surChangement={setMotDePasse} secret
               aide={inscription ? T.AIDE_MOT_DE_PASSE : undefined} />
        {inscription && <Champ etiquette={T.ETIQUETTE_CONFIRMATION} valeur={confirmation} surChangement={setConfirmation} secret />}
        {inscription && (
          <View style={[styles.avertissement, { backgroundColor: c.mielPale }]} accessibilityRole="text">
            <Texte>{T.AVERTISSEMENT_RECUPERATION}</Texte>
          </View>
        )}
        {erreur && <Text accessibilityRole="alert" style={{ color: c.violetFonce, fontWeight: "700" }}>{erreur}</Text>}
        <Bouton
          titre={inscription ? (envoi ? T.BOUTON_INSCRIPTION_EN_COURS : T.BOUTON_INSCRIPTION) : envoi ? T.BOUTON_CONNEXION_EN_COURS : T.BOUTON_CONNEXION}
          surAppui={() => void valider()}
          inactif={envoi}
        />
        {inscription && <Texte doux>{T.NOTE_CONFIDENTIALITE}</Texte>}
      </Carte>
    </Ecran>
  );
}

const styles = StyleSheet.create({
  entete: { gap: 6, paddingTop: 8 },
  titre: { fontSize: 30, fontFamily: POLICE_TITRE },
  onglets: { flexDirection: "row", borderRadius: RAYONS.petit, padding: 4 },
  onglet: { flex: 1, alignItems: "center", paddingVertical: 10, borderRadius: RAYONS.petit - 2 },
  champ: { gap: 6 },
  etiquette: { fontSize: 15, fontWeight: "700" },
  saisie: { borderWidth: 1, borderRadius: RAYONS.petit, paddingHorizontal: 12, paddingVertical: 10, fontSize: 16 },
  avertissement: { borderRadius: RAYONS.petit, padding: 12 },
});
