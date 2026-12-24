/**
 * Accueil de l'apprenant sur mobile (MOBILE-1, 24/12/2026) : même contenu que la page web /accueil (ACCUEIL-2,
 * pages/AccueilApprenant.tsx), mêmes appels et mêmes règles, partagés (frontend/src) : « Bienvenue » la première fois
 * (marque posée à l'inscription, mode d'emploi ouvert), « Bonjour » ou « Bonsoir » ensuite ; prochain défi (aperçu de
 * la recommandation : rien n'est enregistré), parcours, dernière réponse, conseil du jour.
 * MOBILE-2 (24/12/2026) : onglet « Accueil » ; l'objectif choisi sur la carte est pris en compte (trousseau) ;
 * « Relever le défi » ouvre l'onglet Exercice, « Choisir sur la carte » l'onglet Progression ; relu au retour sur
 * l'onglet. « Se déconnecter » passe dans Profil, comme sur le web.
 */
import { router } from "expo-router";
import { useEffect, useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";

import { conseilDuJour, salutation } from "../../../frontend/src/accueil/accueil";
import { lireApercuRecommandation, lireEtat, lireHistorique, lireReferentiel } from "../../../frontend/src/api/tuteur";
import { ilYa, pourcentage } from "../../../frontend/src/format";
import { useAppel } from "../../../frontend/src/hooks/useAppel";
import { motivation } from "../../../frontend/src/justification/motivation";
import { bienvenueAVoir, bienvenueVue } from "../../../frontend/src/session/bienvenue";
import * as A from "../../../frontend/src/textes/accueil";
import { CHAPO_BIENVENUE, ETAPES_BIENVENUE, TITRE_BIENVENUE, TITRE_ETAPES } from "../../../frontend/src/textes/bienvenue";
import { LIBELLES_VERDICT } from "../../../frontend/src/textes/historique";
import { Bouton, Carte, Chargement, Ecran, Lien, MessageErreur, Texte } from "../../src/composants/base";
import { useRelireAuRetour } from "../../src/outils/focus";
import { useObjectifCourant } from "../../src/session/objectif";
import { useSession } from "../../src/session/session";
import { trousseau } from "../../src/session/trousseau";
import { CHARGEMENT_ACCUEIL, CONSEILS_MOBILE } from "../../src/textes/mobile";
import { POLICE_TITRE, RAYONS, useCouleurs } from "../../src/theme/couleurs";

async function charger(apprenantId: string, objectif: string | null) {
  const [referentiel, etat, recommandation, historique] = await Promise.all([
    lireReferentiel(),
    lireEtat(apprenantId),
    lireApercuRecommandation(apprenantId, objectif), // aperçu : rien n'est enregistré
    lireHistorique(apprenantId),
  ]);
  return { referentiel, etat, recommandation, historique };
}

/** Mode d'emploi en quatre étapes, ouvert à la première visite, repliable ensuite. */
function ModeEmploi({ ouvertAuDepart }: { ouvertAuDepart: boolean }) {
  const c = useCouleurs();
  const [ouvert, setOuvert] = useState(ouvertAuDepart);
  return (
    <Carte>
      <Pressable accessibilityRole="button" accessibilityState={{ expanded: ouvert }} onPress={() => setOuvert((o) => !o)}>
        <Text style={[styles.resume, { color: c.violetFonce }]}>{ouvert ? `${TITRE_ETAPES} ▴` : `${A.RESUME_MODE_EMPLOI} ▾`}</Text>
      </Pressable>
      {ouvert &&
        ETAPES_BIENVENUE.map((etape, i) => (
          <View key={etape.titre} style={styles.etape}>
            <Text style={[styles.numero, { backgroundColor: c.violetPale, color: c.violetFonce }]}>{i + 1}</Text>
            <View style={styles.flexible}>
              <Texte gras>{etape.titre}</Texte>
              <Texte doux>{etape.texte}</Texte>
            </View>
          </View>
        ))}
    </Carte>
  );
}

export default function Accueil() {
  const { session } = useSession();
  if (!session) return null; // la disposition des onglets renvoie déjà à la connexion
  return <AccueilConnecte apprenantId={session.pseudonyme} />;
}

function AccueilConnecte({ apprenantId }: { apprenantId: string }) {
  const c = useCouleurs();
  const [objectif] = useObjectifCourant();
  // Lue une fois au montage, avant d'être effacée : la première visite le reste pendant tout l'affichage.
  const [premiere] = useState(() => bienvenueAVoir(trousseau, apprenantId));
  useEffect(() => bienvenueVue(trousseau, apprenantId), [apprenantId]);
  const { chargement, donnees, erreur, relancer } = useAppel(() => charger(apprenantId, objectif), [apprenantId, objectif]);
  useRelireAuRetour(relancer);

  const titre = premiere ? TITRE_BIENVENUE.replace("{p}", apprenantId) : salutation(apprenantId, new Date().getHours());
  const entete = (
    <View style={styles.entete}>
      <Text style={[styles.surtitre, { color: c.violetFonce }]}>{premiere ? A.SURTITRE_PREMIERE : A.SURTITRE_ACCUEIL}</Text>
      <Text style={[styles.titre, { color: c.encre }]}>{titre}</Text>
      <Texte doux>{premiere ? CHAPO_BIENVENUE : A.CHAPO_RETOUR}</Texte>
    </View>
  );

  if (chargement && !donnees) return <Ecran>{entete}<Chargement texte={CHARGEMENT_ACCUEIL} /></Ecran>;
  if (erreur || !donnees) return <Ecran>{entete}<MessageErreur message={erreur ?? "Réponse vide"} relancer={relancer} /></Ecran>;

  const { referentiel, etat, recommandation, historique } = donnees;
  const nom = (id: string) => referentiel.competences.find((k) => k.id === id)?.nom ?? id;
  const noyau = referentiel.competences.filter((k) => k.noyau);
  const declarees = noyau.filter((k) => etat.declarees_maitrisees.includes(k.id)).length;
  const travaillees = noyau.filter((k) => k.id in etat.maitrise).length;
  const justes = etat.historique.filter(([, ok]) => ok).length;
  const visee = recommandation.statut === "ok" ? recommandation.justification.competence ?? null : null;
  const avancement = visee ? etat.avancement?.[visee] : undefined;
  const motif = recommandation.statut === "ok" ? motivation(recommandation, nom, etat.maitrise) : null;
  const derniere = historique.reponses[0];
  const messageStatut = { termine: A.DEFI_TERMINE, objectif_atteint: A.DEFI_OBJECTIF_ATTEINT, aucun_candidat: A.DEFI_AUCUN };
  const couleurVerdict = !derniere ? c.encre : !derniere.comptee ? c.encreDouce : derniere.correct ? c.sauge : c.miel;

  return (
    <Ecran>
      {entete}
      {premiere && <ModeEmploi ouvertAuDepart />}

      <Carte titre={A.TITRE_DEFI} accent={c.violetPale}>
        {recommandation.statut === "ok" && visee ? (
          <>
            <View style={styles.ligne}>
              <Text style={[styles.pastille, { backgroundColor: c.violetPale, color: c.violetFonce }]}>{visee}</Text>
              <Texte gras>{nom(visee)}</Texte>
            </View>
            {motif?.accroche && <Texte>{motif.accroche}</Texte>}
            {motif?.phrases[0] && <Texte doux>{motif.phrases[0]}</Texte>}
          </>
        ) : (
          <Texte>{recommandation.statut !== "ok" ? messageStatut[recommandation.statut] : A.DEFI_AUCUN}</Texte>
        )}
        {objectif && <Texte doux>{A.DEFI_OBJECTIF.replace("{o}", `${objectif} · ${nom(objectif)}`)}</Texte>}
        {recommandation.statut === "ok" && <Bouton titre={A.BOUTON_RELEVER} surAppui={() => router.navigate("/exercice")} />}
        <Bouton titre={A.BOUTON_CARTE} surAppui={() => router.navigate("/progression")} secondaire />
      </Carte>

      <Carte titre={A.TITRE_PARCOURS}>
        <View style={styles.chiffres}>
          {[
            [`${declarees} / ${noyau.length}`, A.LIBELLE_MAITRISEES],
            [String(travaillees), A.LIBELLE_TRAVAILLEES],
            [etat.historique.length ? pourcentage(justes / etat.historique.length) : "—", A.LIBELLE_JUSTES],
          ].map(([valeur, libelle]) => (
            <View key={libelle} style={[styles.chiffre, { backgroundColor: c.papierFonce }]}>
              <Text style={[styles.valeur, { color: c.encre }]}>{valeur}</Text>
              <Text style={{ color: c.encreDouce, fontSize: 13, textAlign: "center" }}>{libelle}</Text>
            </View>
          ))}
        </View>
        {visee && avancement && (
          <View style={styles.avancement}>
            <Texte doux>
              {A.AVANCEMENT_EN_COURS.replace("{c}", `${visee} · ${nom(visee)}`).replace("{v}", String(avancement.valides)).replace("{t}", String(avancement.total))}
            </Texte>
            <View style={[styles.barre, { backgroundColor: c.papierFonce }]}>
              <View style={{ width: `${(100 * avancement.valides) / Math.max(avancement.total, 1)}%`, backgroundColor: c.sauge, height: "100%", borderRadius: 6 }} />
            </View>
          </View>
        )}
        <Lien titre={A.LIEN_CARTE} surAppui={() => router.navigate("/progression")} />
      </Carte>

      <Carte titre={A.TITRE_DERNIERE}>
        {derniere ? (
          <>
            <Text style={{ color: couleurVerdict, fontWeight: "700", fontSize: 16 }}>{LIBELLES_VERDICT[derniere.statut_execution]}</Text>
            <Texte>{derniere.competence ? `${derniere.competence} · ${nom(derniere.competence)}` : derniere.exercice_id}</Texte>
            <Texte doux>{ilYa(derniere.horodatage)}</Texte>
          </>
        ) : (
          <Texte doux>{A.AUCUNE_REPONSE}</Texte>
        )}
        {derniere && <Lien titre={A.LIEN_HISTORIQUE} surAppui={() => router.navigate("/profil")} />}
      </Carte>

      <Carte titre={A.TITRE_CONSEIL} accent={c.lavandePale}>
        <Texte>{conseilDuJour(new Date(), CONSEILS_MOBILE)}</Texte>
      </Carte>

      {!premiere && <ModeEmploi ouvertAuDepart={false} />}
    </Ecran>
  );
}

const styles = StyleSheet.create({
  entete: { gap: 6, paddingTop: 4 },
  surtitre: { fontSize: 13, fontWeight: "700", letterSpacing: 1.2, textTransform: "uppercase" },
  titre: { fontSize: 30, fontFamily: POLICE_TITRE },
  resume: { fontSize: 16, fontWeight: "700" },
  etape: { flexDirection: "row", gap: 12, alignItems: "flex-start" },
  numero: { width: 30, height: 30, borderRadius: 15, textAlign: "center", lineHeight: 30, fontWeight: "700", overflow: "hidden" },
  flexible: { flex: 1, gap: 2 },
  ligne: { flexDirection: "row", gap: 8, alignItems: "center" },
  pastille: { paddingHorizontal: 10, paddingVertical: 3, borderRadius: 999, fontWeight: "700", overflow: "hidden" },
  chiffres: { flexDirection: "row", gap: 8 },
  chiffre: { flex: 1, alignItems: "center", paddingVertical: 10, paddingHorizontal: 4, borderRadius: RAYONS.petit, gap: 2 },
  valeur: { fontSize: 22, fontFamily: POLICE_TITRE },
  avancement: { gap: 6 },
  barre: { height: 10, borderRadius: 6, overflow: "hidden" },
});
