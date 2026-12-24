/**
 * Mini-cours avant l'exercice, sur téléphone (MOBILE-2, 24/12/2026) : même parcours que le web
 * (frontend/src/components/LecteurCours.tsx et MiniCours.tsx) : GET /cours/{competence}, étapes animées (code tapé
 * ligne à ligne, sous-titre), lecture et pause, étape précédente et suivante, vitesse, « Passer le cours ». Calcul du
 * temps partagé avec le web (frontend/src/cours/animation.ts) ; rythme et vitesses : RYTHME_COURS, VITESSES_COURS.
 * Si le téléphone demande moins d'animations, chaque étape s'affiche en entier, sans enchaînement automatique.
 */
import { useEffect, useMemo, useState } from "react";
import { AccessibilityInfo, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";

import { lireCours } from "../../../frontend/src/api/tuteur";
import { avancement, decouperCode, dureeEtape, numeroSection, vueAuTemps } from "../../../frontend/src/cours/animation";
import { useAppel } from "../../../frontend/src/hooks/useAppel";
import { NOMS_DOCUMENTS } from "../../../frontend/src/textes/aide";
import * as K from "../../../frontend/src/textes/cours";
import type { CoursPublic } from "../../../frontend/src/types/api";
import { RYTHME_COURS, VITESSES_COURS } from "../config";
import { POLICE_CODE, POLICE_TITRE, RAYONS, useCouleurs } from "../theme/couleurs";
import { Bouton, Carte, Chargement, Texte } from "./base";
import { TexteEnLigne } from "./MiseEnForme";

/** Vrai si le téléphone demande de réduire les animations (réglage d'accessibilité). */
function useAnimationsReduites(): boolean {
  const [reduites, setReduites] = useState(false);
  useEffect(() => {
    void AccessibilityInfo.isReduceMotionEnabled().then(setReduites);
    const abonnement = AccessibilityInfo.addEventListener("reduceMotionChanged", setReduites);
    return () => abonnement.remove();
  }, []);
  return reduites;
}

function LecteurCours({ cours, surTerminer }: { cours: CoursPublic; surTerminer: () => void }) {
  const c = useCouleurs();
  const reduites = useAnimationsReduites();
  const durees = useMemo(() => cours.etapes.map((e) => dureeEtape(e, RYTHME_COURS)), [cours]);
  const [etape, setEtape] = useState(0);
  const [temps, setTemps] = useState(0);
  const [lecture, setLecture] = useState(true);
  const [vitesse, setVitesse] = useState(VITESSES_COURS[0]);
  const [largeurBarre, setLargeurBarre] = useState(1);
  const derniere = cours.etapes.length - 1;
  const fini = etape === derniere && temps >= durees[derniere];

  // Animations réduites : étape affichée en entier, lecture arrêtée.
  useEffect(() => {
    if (!reduites) return;
    setLecture(false);
    setTemps(durees[etape]);
  }, [reduites, durees, etape]);

  useEffect(() => {
    if (!lecture) return undefined;
    const minuterie = setInterval(() => setTemps((t) => t + RYTHME_COURS.pas * vitesse), RYTHME_COURS.pas);
    return () => clearInterval(minuterie);
  }, [lecture, vitesse]);

  useEffect(() => {
    if (!lecture || temps < durees[etape]) return;
    if (etape < derniere) {
      setEtape(etape + 1);
      setTemps(0);
    } else {
      setLecture(false);
    }
  }, [lecture, temps, etape, derniere, durees]);

  function allerA(index: number): void {
    const cible = Math.max(0, Math.min(derniere, index));
    setEtape(cible);
    setTemps(reduites ? durees[cible] : 0);
    if (!reduites) setLecture(true);
  }

  function basculer(): void {
    if (fini) allerA(0);
    else setLecture((l) => !l);
  }

  function chercher(x: number): void {
    const cible = (x / largeurBarre) * durees.reduce((a, b) => a + b, 0);
    let cumul = 0;
    const index = durees.findIndex((d) => (cumul += d) > cible);
    allerA(index < 0 ? derniere : index);
  }

  const courante = cours.etapes[etape];
  const vue = vueAuTemps(decouperCode(courante.code), temps, RYTHME_COURS);
  const fraction = avancement(durees, etape, temps);
  const document = NOMS_DOCUMENTS[cours.document] ?? cours.document;
  const icone = fini ? "↺" : lecture ? "❚❚" : "▶";
  const libelle = fini ? K.BOUTON_REJOUER : lecture ? K.BOUTON_PAUSE : K.BOUTON_LECTURE;

  return (
    <Carte>
      <Text style={[styles.surtitre, { color: c.violetFonce }]}>{K.SURTITRE_COURS} · {cours.competence_id}</Text>
      <Text accessibilityRole="header" style={[styles.titre, { color: c.encre }]}>{cours.nom}</Text>
      <Texte doux>{K.INTRODUCTION_COURS}</Texte>

      <Pressable onPress={basculer} accessibilityLabel={libelle} style={[styles.ecran, { backgroundColor: c.papierFonce, borderColor: c.trait }]}>
        <Text style={{ color: c.encreDouce, fontSize: 13 }}>
          {K.PREFIXE_SECTION}{numeroSection(courante.passage_id)} · {courante.titre_section}
        </Text>
        {vue.lignes.length > 0 && (
          <ScrollView horizontal>
            <Text style={[styles.console, { color: c.encre }]}>
              {vue.lignes.map((l, i) => (
                <Text key={i} style={l.saisie ? undefined : { color: c.encreDouce }}>
                  {l.texte}
                  {vue.enFrappe && i === vue.lignes.length - 1 ? <Text style={{ color: c.violet }}>▍</Text> : null}
                  {i < vue.lignes.length - 1 ? "\n" : ""}
                </Text>
              ))}
            </Text>
          </ScrollView>
        )}
        {courante.texte && <View accessibilityLiveRegion="polite"><TexteEnLigne texte={courante.texte} /></View>}
      </Pressable>

      <Pressable accessibilityRole="progressbar" accessibilityLabel={K.LIBELLE_AVANCEMENT}
                 accessibilityValue={{ min: 0, max: 100, now: Math.round(fraction * 100) }}
                 onLayout={(e) => setLargeurBarre(Math.max(1, e.nativeEvent.layout.width))}
                 onPress={(e) => chercher(e.nativeEvent.locationX)} style={[styles.barre, { backgroundColor: c.papierFonce }]}>
        <View style={{ width: `${fraction * 100}%`, height: "100%", backgroundColor: c.violet, borderRadius: 4 }} />
      </Pressable>

      <View style={styles.commandes}>
        {[
          { texte: "⏮", libelle: K.BOUTON_PRECEDENTE, action: () => allerA(etape - 1), inactif: etape === 0 },
          { texte: icone, libelle, action: basculer, inactif: false },
          { texte: "⏭", libelle: K.BOUTON_SUIVANTE, action: () => allerA(etape + 1), inactif: etape === derniere },
        ].map((b) => (
          <Pressable key={b.libelle} accessibilityRole="button" accessibilityLabel={b.libelle} disabled={b.inactif} onPress={b.action}
                     style={[styles.rond, { borderColor: c.violet, opacity: b.inactif ? 0.4 : 1 }]}>
            <Text style={{ color: c.violetFonce, fontSize: 16, fontWeight: "700" }}>{b.texte}</Text>
          </Pressable>
        ))}
        <Text style={{ color: c.encreDouce, marginLeft: 4 }}>{K.LIBELLE_ETAPE} {etape + 1} / {cours.etapes.length}</Text>
      </View>
      <View style={styles.commandes} accessibilityLabel={K.LIBELLE_VITESSE}>
        {VITESSES_COURS.map((v) => (
          <Pressable key={v} accessibilityRole="button" accessibilityState={{ selected: v === vitesse }} onPress={() => setVitesse(v)}
                     style={[styles.vitesse, { borderColor: c.trait }, v === vitesse && { backgroundColor: c.violetPale, borderColor: c.violet }]}>
            <Text style={{ color: v === vitesse ? c.violetFonce : c.encreDouce, fontWeight: "700" }}>{String(v).replace(".", ",")}×</Text>
          </Pressable>
        ))}
      </View>
      <Bouton titre={fini ? K.BOUTON_COMMENCER : K.BOUTON_PASSER} surAppui={surTerminer} secondaire={!fini} />
      <Texte doux>
        {K.PREFIXE_SOURCE} {document} {cours.version}, {K.PREFIXE_SECTION}{numeroSection(courante.passage_id)} « {courante.titre_section} ».
      </Texte>
    </Carte>
  );
}

/** Charge le cours de la compétence ; cours vide ou absent : on passe (ou on propose de passer) à l'exercice. */
export function MiniCours({ competence, surTerminer }: { competence: string; surTerminer: () => void }) {
  const { chargement, donnees, erreur } = useAppel(() => lireCours(competence), [competence]);
  const vide = donnees !== null && donnees.etapes.length === 0;
  useEffect(() => {
    if (vide) surTerminer();
  }, [vide, surTerminer]);
  if (chargement) return <Chargement texte={K.CHARGEMENT_COURS} />;
  if (erreur || !donnees) {
    return (
      <Carte>
        <Texte>{K.ERREUR_COURS}</Texte>
        <Bouton titre={K.BOUTON_PASSER} surAppui={surTerminer} />
      </Carte>
    );
  }
  if (vide) return null;
  return <LecteurCours cours={donnees} surTerminer={surTerminer} />;
}

const styles = StyleSheet.create({
  surtitre: { fontSize: 13, fontWeight: "700", letterSpacing: 1.2, textTransform: "uppercase" },
  titre: { fontSize: 24, fontFamily: POLICE_TITRE },
  ecran: { borderWidth: 1, borderRadius: RAYONS.petit, padding: 14, gap: 10, minHeight: 160 },
  console: { fontFamily: POLICE_CODE, fontSize: 14, lineHeight: 20 },
  barre: { height: 10, borderRadius: 5, overflow: "hidden" },
  commandes: { flexDirection: "row", alignItems: "center", gap: 8, flexWrap: "wrap" },
  rond: { width: 44, height: 44, borderRadius: 22, borderWidth: 2, alignItems: "center", justifyContent: "center" },
  vitesse: { borderWidth: 1, borderRadius: 999, paddingHorizontal: 12, paddingVertical: 6 },
});
