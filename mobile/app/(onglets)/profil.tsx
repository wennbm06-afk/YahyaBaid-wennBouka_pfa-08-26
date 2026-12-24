/**
 * Onglet « Profil » du téléphone (MOBILE-3, 24/12/2026) : même contenu que la page web (frontend/src/pages/
 * Profil.tsx) : compte (GET /moi), objectif, raccourcis, mot de passe, appareils connectés, historique des réponses,
 * limites du démonstrateur ; plus « Se déconnecter » (le web l'a dans son en-tête). Relu au retour sur l'onglet.
 */
import { router } from "expo-router";
import { useCallback, useState } from "react";
import { StyleSheet, Text, View } from "react-native";

import { lireProfil } from "../../../frontend/src/api/comptes";
import { lireEtat, lireReferentiel } from "../../../frontend/src/api/tuteur";
import { dateLongue } from "../../../frontend/src/format";
import { useAppel } from "../../../frontend/src/hooks/useAppel";
import * as K from "../../../frontend/src/textes/compte";
import { Bouton, Carte, Chargement, Ecran, EnTete, MessageErreur, Texte } from "../../src/composants/base";
import { EncartLimites, HistoriqueReponses } from "../../src/composants/profil/Historique";
import { ChangementMotDePasse, SessionsOuvertes } from "../../src/composants/profil/Securite";
import { useRelireAuRetour } from "../../src/outils/focus";
import { useObjectifCourant } from "../../src/session/objectif";
import { useSession } from "../../src/session/session";
import { BOUTON_SE_DECONNECTER } from "../../src/textes/mobile";
import { POLICE_TITRE, useCouleurs } from "../../src/theme/couleurs";

export default function EcranProfil() {
  const { session } = useSession();
  if (!session) return null;
  return <Profil apprenantId={session.pseudonyme} />;
}

function Profil({ apprenantId }: { apprenantId: string }) {
  const c = useCouleurs();
  const { fermer } = useSession();
  const [objectif, choisirObjectif] = useObjectifCourant();
  const { chargement, donnees, erreur, relancer } = useAppel(
    () => Promise.all([lireProfil(), lireReferentiel(), lireEtat(apprenantId)]).then(([profil, referentiel, etat]) => ({ profil, referentiel, etat })),
    [apprenantId],
  );
  // Version de l'historique : augmentée au retour sur l'onglet, pour relire aussi les réponses.
  const [version, setVersion] = useState(0);
  useRelireAuRetour(useCallback(() => {
    relancer();
    setVersion((v) => v + 1);
  }, [relancer]));

  const deconnexion = <Bouton titre={BOUTON_SE_DECONNECTER} surAppui={() => void fermer()} secondaire />;
  if (chargement && !donnees) return <Ecran><Chargement texte={K.CHARGEMENT_PROFIL} /></Ecran>;
  if (erreur || !donnees) return <Ecran><MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} />{deconnexion}</Ecran>;

  const { profil, referentiel, etat } = donnees;
  const nom = (id: string) => referentiel.competences.find((k) => k.id === id)?.nom ?? id;
  const noyau = referentiel.competences.filter((k) => k.noyau).length;

  return (
    <Ecran>
      <EnTete surtitre={K.SURTITRE_PROFIL} titre={K.TITRE_PROFIL} />
      <Carte titre={K.TITRE_COMPTE}>
        <View style={styles.identite}>
          <Text style={[styles.avatar, { backgroundColor: c.violet, color: c.surViolet }]} accessibilityElementsHidden>
            {profil.pseudonyme.charAt(0).toUpperCase()}
          </Text>
          <View style={styles.flexible}>
            <Text style={[styles.nom, { color: c.encre }]}>{profil.pseudonyme}</Text>
            <Texte doux>{K.LIBELLE_MEMBRE_DEPUIS} {dateLongue(profil.cree_le)}</Texte>
          </View>
        </View>
        {[
          [K.LIBELLE_SESSIONS, String(profil.sessions_actives)],
          [K.LIBELLE_MAITRISEES, `${etat.declarees_maitrisees.length} / ${noyau}`],
          [K.LIBELLE_REPONSES, String(etat.historique.length)],
        ].map(([libelle, valeur]) => (
          <View key={libelle} style={styles.mesure}>
            <View style={styles.flexible}><Texte doux>{libelle}</Texte></View>
            <Texte gras>{valeur}</Texte>
          </View>
        ))}
        <Texte doux>{K.NOTE_SESSIONS}</Texte>
      </Carte>

      <Carte titre={K.TITRE_OBJECTIF}>
        {objectif ? (
          <Texte>{K.OBJECTIF_CHOISI} <Text style={{ fontWeight: "700" }}>{objectif} · {nom(objectif)}</Text></Texte>
        ) : (
          <Texte>{K.OBJECTIF_AUCUN}</Texte>
        )}
        <Bouton titre={K.BOUTON_CHOISIR_OBJECTIF} surAppui={() => router.navigate("/progression")} secondaire />
        {objectif && <Bouton titre={K.BOUTON_LAISSER_TUTEUR} surAppui={() => choisirObjectif(null)} secondaire />}
        <Text style={[styles.sousTitre, { color: c.encre }]}>{K.TITRE_RACCOURCIS}</Text>
        <Bouton titre={K.LIEN_EXERCICE} surAppui={() => router.navigate("/exercice")} />
        <Bouton titre={K.LIEN_PROGRESSION} surAppui={() => router.navigate("/progression")} secondaire />
      </Carte>

      <ChangementMotDePasse surChangement={relancer} />
      <SessionsOuvertes key={`sessions-${version}`} surChangement={relancer} />
      <HistoriqueReponses apprenantId={apprenantId} nom={nom} version={version} />
      <EncartLimites />
      {deconnexion}
    </Ecran>
  );
}

const styles = StyleSheet.create({
  identite: { flexDirection: "row", gap: 14, alignItems: "center" },
  avatar: { width: 56, height: 56, borderRadius: 28, textAlign: "center", lineHeight: 56, fontSize: 26, fontWeight: "800", overflow: "hidden" },
  nom: { fontSize: 22, fontFamily: POLICE_TITRE },
  flexible: { flex: 1 },
  mesure: { flexDirection: "row", alignItems: "center" },
  sousTitre: { fontSize: 18, fontFamily: POLICE_TITRE, marginTop: 6 },
});
