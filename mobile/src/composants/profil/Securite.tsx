/**
 * Sécurité du compte dans le Profil du téléphone (MOBILE-3, 24/12/2026) : changement du mot de passe (règles
 * partagées : frontend/src/session/compte.ts) et appareils connectés (GET /moi/sessions, fermeture d'une session,
 * des autres, ou de toutes). Mêmes textes et mêmes règles que le web (pages/Profil.tsx, components/
 * SessionsOuvertes.tsx). Ce téléphone apparaît comme « Application mobile » (en-tête PFA08Mobile, MOBILE-1).
 */
import { useState } from "react";
import { StyleSheet, Text, View } from "react-native";

import { changerMotDePasse, deconnecterAutres, deconnecterPartout, fermerSession, lireSessions } from "../../../../frontend/src/api/comptes";
import { dateHeure, ilYa } from "../../../../frontend/src/format";
import { useAppel } from "../../../../frontend/src/hooks/useAppel";
import { controlerChangement, messageErreurChangement } from "../../../../frontend/src/session/compte";
import * as K from "../../../../frontend/src/textes/compte";
import * as T from "../../../../frontend/src/textes/sessions";
import type { SessionVisible } from "../../../../frontend/src/types/sessions";
import { useSession } from "../../session/session";
import { useCouleurs } from "../../theme/couleurs";
import { Bouton, Carte, Chargement, Lien, MessageErreur, Texte } from "../base";
import { Champ } from "../Champ";

/** Changement du mot de passe : les autres sessions sont fermées par le serveur. */
export function ChangementMotDePasse({ surChangement }: { surChangement: () => void }) {
  const c = useCouleurs();
  const [ancien, setAncien] = useState("");
  const [nouveau, setNouveau] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [envoi, setEnvoi] = useState(false);
  const [message, setMessage] = useState<{ ok: boolean; texte: string } | null>(null);

  async function valider(): Promise<void> {
    const probleme = controlerChangement(nouveau, confirmation);
    if (probleme) return setMessage({ ok: false, texte: probleme });
    setEnvoi(true);
    setMessage(null);
    try {
      await changerMotDePasse(ancien, nouveau);
      setMessage({ ok: true, texte: K.SUCCES_MOT_DE_PASSE });
      setAncien("");
      setNouveau("");
      setConfirmation("");
      surChangement();
    } catch (e) {
      setMessage({ ok: false, texte: messageErreurChangement(e) });
    } finally {
      setEnvoi(false);
    }
  }

  return (
    <Carte titre={K.TITRE_MOT_DE_PASSE}>
      <Champ etiquette={K.ETIQUETTE_ANCIEN} valeur={ancien} surChangement={setAncien} secret inactif={envoi} />
      <Champ etiquette={K.ETIQUETTE_NOUVEAU} valeur={nouveau} surChangement={setNouveau} secret aide={K.AIDE_MOT_DE_PASSE} inactif={envoi} />
      <Champ etiquette={K.ETIQUETTE_CONFIRMATION} valeur={confirmation} surChangement={setConfirmation} secret inactif={envoi} />
      {message && (
        <Text accessibilityRole={message.ok ? undefined : "alert"} style={{ color: message.ok ? c.sauge : c.violetFonce, fontWeight: "700", fontSize: 15 }}>
          {message.texte}
        </Text>
      )}
      <Bouton titre={envoi ? K.BOUTON_CHANGER_EN_COURS : K.BOUTON_CHANGER} surAppui={() => void valider()} inactif={envoi || ancien === "" || nouveau === ""} />
    </Carte>
  );
}

/** Appareils où le compte est ouvert ; la session de ce téléphone est marquée. */
export function SessionsOuvertes({ surChangement }: { surChangement: () => void }) {
  const c = useCouleurs();
  const { fermer } = useSession();
  const { chargement, donnees, erreur, relancer } = useAppel(() => lireSessions(), []);
  const [envoi, setEnvoi] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  async function agir(action: () => Promise<unknown>, succes: string): Promise<void> {
    setEnvoi(true);
    setMessage(null);
    try {
      await action();
      setMessage(succes);
    } catch {
      // session déjà fermée ailleurs (404) : la liste relue dira ce qui reste
    } finally {
      setEnvoi(false);
      relancer();
      surChangement();
    }
  }
  async function toutFermer(): Promise<void> {
    setEnvoi(true);
    try {
      await deconnecterPartout();
    } finally {
      await fermer();
    }
  }

  let contenu;
  if (chargement && !donnees) contenu = <Chargement texte={T.CHARGEMENT_SESSIONS} />;
  else if (erreur || !donnees) contenu = <MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />;
  else {
    const autres = donnees.filter((s) => !s.actuelle).length;
    const ligne = (s: SessionVisible) => (
      <View key={s.identifiant} style={[styles.session, { borderColor: s.actuelle ? c.violet : c.trait, backgroundColor: s.actuelle ? c.violetPale : c.carte }]}>
        <Texte gras>
          {s.appareil ?? T.APPAREIL_INCONNU}
          {s.actuelle ? <Text style={{ color: c.violetFonce }}>{`  · ${T.MARQUE_ACTUELLE}`}</Text> : null}
        </Texte>
        <Texte doux>
          {s.vue_le ? `${T.LIGNE_ACTIVITE.replace("{d}", ilYa(s.vue_le))} · ` : ""}
          {T.LIGNE_OUVERTE.replace("{d}", dateHeure(s.cree_le))}
        </Texte>
        {s.actuelle ? (
          <Lien titre={T.BOUTON_ME_DECONNECTER} surAppui={() => void fermer()} inactif={envoi} />
        ) : (
          <Lien titre={T.BOUTON_FERMER_SESSION} surAppui={() => void agir(() => fermerSession(s.identifiant), T.SESSION_FERMEE)} inactif={envoi} />
        )}
      </View>
    );
    contenu = (
      <>
        {donnees.map(ligne)}
        <Texte doux>{autres === 0 ? T.AUCUNE_AUTRE : T.AUTRES_SESSIONS.replace("{n}", String(autres))}</Texte>
        {message && <Text style={{ color: c.sauge, fontWeight: "700" }}>{message}</Text>}
        <Bouton titre={T.BOUTON_FERMER_AUTRES} surAppui={() => void agir(deconnecterAutres, T.AUTRES_FERMEES)} inactif={envoi || autres === 0} secondaire />
        <Lien titre={T.BOUTON_TOUT_FERMER} surAppui={() => void toutFermer()} inactif={envoi} />
      </>
    );
  }
  return (
    <Carte titre={T.TITRE_SECURITE}>
      <Texte doux>{T.INTRO_SESSIONS}</Texte>
      {contenu}
    </Carte>
  );
}

const styles = StyleSheet.create({
  session: { borderWidth: 1, borderRadius: 14, padding: 12, gap: 4 },
});
