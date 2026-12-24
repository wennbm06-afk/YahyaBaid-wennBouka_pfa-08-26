/**
 * Carte des compétences du téléphone (MOBILE-3, 24/12/2026) : même dessin et mêmes règles que le web
 * (frontend/src/components/CarteCompetences.tsx) : disposition en colonnes (frontend/src/carte/disposition.ts),
 * lecture des nœuds (frontend/src/carte/lecture.ts), tous deux partagés ; dessin en react-native-svg, défilant
 * horizontalement. Toucher un nœud ouvre sa fiche (« Travailler cette compétence » ou « Laisser le tuteur choisir »).
 */
import { useMemo, useState } from "react";
import { ScrollView, StyleSheet, Text, View } from "react-native";
import Svg, { Circle, G, Path, Text as TexteSvg } from "react-native-svg";

import { disposer } from "../../../../frontend/src/carte/disposition";
import {
  cheminArc,
  compteurCompetence,
  descriptionNoeud,
  type EtatCompetence,
  estIncomplete,
  etatCompetence,
  etiquetteCarte,
  LIBELLES_ETAT,
} from "../../../../frontend/src/carte/lecture";
import { LIBELLES_ARC, pourcentage } from "../../../../frontend/src/format";
import * as P from "../../../../frontend/src/textes/parcours";
import * as T from "../../../../frontend/src/textes/progression";
import type { AvancementParcours, CompetencePublique } from "../../../../frontend/src/types/api";
import { GEOMETRIE_CARTE, LONGUEUR_ETIQUETTE_CARTE } from "../../config";
import { POLICE_TITRE, useCouleurs } from "../../theme/couleurs";
import { Bouton, Pastille, Texte } from "../base";

/** Échelle du dessin sur téléphone (le web l'affiche au moins à 72 % de sa taille, comme ici). */
const ECHELLE = 0.72;

interface Props {
  competences: CompetencePublique[];
  maitrise: Record<string, number>;
  declarees: string[];
  avancement: Record<string, AvancementParcours>;
  maitriseInitiale: number;
  competenceVisee: string | null;
  objectif: string | null;
  prerequisProposes: string[];
  surChoixObjectif: (competence: string | null) => void;
  surSelection: (competence: string) => void;
}

export function CarteCompetences(p: Props) {
  const c = useCouleurs();
  const disposition = useMemo(() => disposer(p.competences, GEOMETRIE_CARTE), [p.competences]);
  const [selection, setSelection] = useState<string | null>(p.objectif ?? p.competenceVisee);
  const { rayon } = GEOMETRIE_CARTE;
  const circonference = 2 * Math.PI * rayon;
  const valeur = (id: string) => p.maitrise[id] ?? p.maitriseInitiale;
  const etat = (id: string): EtatCompetence => etatCompetence(id, p.maitrise, p.declarees);
  const incomplete = (id: string) => estIncomplete(id, p.maitrise, p.avancement, p.competenceVisee, p.objectif);
  const compteur = (id: string) => compteurCompetence(id, p.maitrise, p.avancement);
  const choisie = p.competences.find((k) => k.id === selection) ?? null;
  const couleurAnneau: Record<EtatCompetence, string> = { maitrisee: c.sauge, "en-cours": c.miel, "a-priori": c.apriori };
  const choisir = (id: string) => {
    setSelection(id);
    p.surSelection(id);
  };

  return (
    <View style={styles.cadre}>
      <ScrollView horizontal showsHorizontalScrollIndicator accessibilityLabel={T.ARIA_CARTE}>
        <Svg width={disposition.largeur * ECHELLE} height={disposition.hauteur * ECHELLE} viewBox={`0 0 ${disposition.largeur} ${disposition.hauteur}`}>
          {disposition.arcs.map((arc) => {
            const a = disposition.noeuds.get(arc.source)!;
            const b = disposition.noeuds.get(arc.cible)!;
            const actif = arc.cible === selection || arc.source === selection;
            return (
              <Path key={`${arc.source}-${arc.cible}`} d={cheminArc(a, b, rayon)} fill="none" stroke={actif ? c.lavande : c.apriori}
                    strokeWidth={actif ? 3 : 2} strokeDasharray={arc.type === "recommandee" ? "7 6" : undefined} />
            );
          })}
          {p.competences.map((k) => {
            const n = disposition.noeuds.get(k.id)!;
            const e = etat(k.id);
            const visee = k.id === p.competenceVisee;
            const estObjectif = k.id === p.objectif;
            const propose = p.prerequisProposes.includes(k.id);
            const choisi = k.id === selection;
            const nombre = compteur(k.id);
            const bord = estObjectif ? c.violet : propose ? c.miel : choisi ? c.lavande : c.papierFonce;
            return (
              <G key={k.id} x={n.x} y={n.y} onPress={() => choisir(k.id)} accessible accessibilityRole="button"
                 accessibilityState={{ selected: choisi }}
                 accessibilityLabel={descriptionNoeud({ id: k.id, nom: k.nom, valeur: valeur(k.id), etat: e, objectif: estObjectif, propose, visee, compteur: nombre, incomplete: incomplete(k.id) })}>
                <Circle r={rayon + 14} fill="transparent" />
                {visee && <Circle r={rayon + 9} fill="none" stroke={c.violet} strokeWidth={2.5} />}
                {incomplete(k.id) && <Circle r={rayon + 6} fill="none" stroke={c.encreDouce} strokeWidth={1.5} strokeDasharray="2 4" />}
                <Circle r={rayon} fill={choisi ? c.violetPale : e === "maitrisee" ? c.saugePale : c.carte} stroke={bord}
                        strokeWidth={estObjectif ? 3 : propose ? 2.5 : 7} strokeDasharray={propose && !estObjectif ? "3 3" : undefined} />
                <Circle r={rayon} fill="none" stroke={couleurAnneau[e]} strokeWidth={7} strokeLinecap="round"
                        strokeDasharray={`${circonference * valeur(k.id)} ${circonference}`} rotation={-90} />
                <TexteSvg y={nombre ? -rayon * 0.16 + 5 : 5} textAnchor="middle" fontSize={14} fontWeight="800" fill={c.encre}>{k.id}</TexteSvg>
                {nombre && <TexteSvg y={rayon * 0.5 + 3} textAnchor="middle" fontSize={10} fill={c.encreDouce}>{nombre}</TexteSvg>}
                <TexteSvg y={rayon + 20} textAnchor="middle" fontSize={13} fontWeight={choisi ? "800" : "600"} fill={choisi ? c.encre : c.encreDouce}>
                  {etiquetteCarte(k.nom, LONGUEUR_ETIQUETTE_CARTE)}
                </TexteSvg>
                {(estObjectif || visee) && (
                  <TexteSvg y={-rayon - 13} textAnchor="middle" fontSize={11} fontWeight="800" fill={estObjectif ? c.violetFonce : c.violet}>
                    {estObjectif ? T.DRAPEAU_OBJECTIF : T.DRAPEAU_DEFI}
                  </TexteSvg>
                )}
              </G>
            );
          })}
        </Svg>
      </ScrollView>

      <View style={styles.legende}>
        {(Object.keys(LIBELLES_ETAT) as EtatCompetence[]).map((e) => (
          <View key={e} style={styles.item}>
            <View style={[styles.rond, { borderColor: couleurAnneau[e], backgroundColor: e === "maitrisee" ? c.saugePale : c.carte }]} />
            <Text style={{ color: c.encreDouce, fontSize: 13 }}>{LIBELLES_ETAT[e]}</Text>
          </View>
        ))}
        <View style={styles.item}><View style={[styles.trait, { borderColor: c.apriori }]} /><Text style={{ color: c.encreDouce, fontSize: 13 }}>{T.LEGENDE_OBLIGATOIRE}</Text></View>
        <View style={styles.item}><View style={[styles.trait, { borderColor: c.apriori, borderStyle: "dashed" }]} /><Text style={{ color: c.encreDouce, fontSize: 13 }}>{T.LEGENDE_RECOMMANDE}</Text></View>
        {p.prerequisProposes.length > 0 && (
          <View style={styles.item}><View style={[styles.rond, { borderColor: c.miel, borderStyle: "dashed" }]} /><Text style={{ color: c.encreDouce, fontSize: 13 }}>{T.LEGENDE_PROPOSE}</Text></View>
        )}
        {p.competences.some((k) => incomplete(k.id)) && (
          <View style={styles.item}><View style={[styles.rond, { borderColor: c.encreDouce, borderStyle: "dotted", borderWidth: 1.5 }]} /><Text style={{ color: c.encreDouce, fontSize: 13 }}>{P.LEGENDE_INCOMPLETE}</Text></View>
        )}
      </View>

      {choisie && (
        <View style={[styles.fiche, { backgroundColor: c.papierFonce }]} accessibilityLiveRegion="polite">
          <View style={styles.item}>
            <Pastille texte={choisie.id} />
            <Text style={[styles.nom, { color: c.encre }]}>{choisie.nom}</Text>
            <Text style={{ color: c.encre, fontWeight: "800", fontSize: 18 }}>{pourcentage(valeur(choisie.id))}</Text>
          </View>
          <Texte>{choisie.description}</Texte>
          <Texte doux>
            {LIBELLES_ETAT[etat(choisie.id)]}
            {choisie.prerequis.length > 0 && T.FICHE_APPUI.replace("{p}", choisie.prerequis.map((q) => `${q.source} (${LIBELLES_ARC[q.type]})`).join(", "))}
          </Texte>
          {p.avancement[choisie.id] && (
            <Texte doux>
              {P.FICHE_AVANCEMENT.replace("{v}", String(p.avancement[choisie.id].valides)).replace("{t}", String(p.avancement[choisie.id].total))}
              {incomplete(choisie.id) && ` · ${P.FICHE_INCOMPLETE}`}
            </Texte>
          )}
          {choisie.id === p.objectif ? (
            <Bouton titre={T.BOUTON_LAISSER_FICHE} surAppui={() => p.surChoixObjectif(null)} secondaire />
          ) : (
            <Bouton titre={T.BOUTON_TRAVAILLER_FICHE} surAppui={() => p.surChoixObjectif(choisie.id)} />
          )}
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  cadre: { gap: 12 },
  legende: { flexDirection: "row", flexWrap: "wrap", gap: 12 },
  item: { flexDirection: "row", alignItems: "center", gap: 6, flexWrap: "wrap" },
  rond: { width: 14, height: 14, borderRadius: 7, borderWidth: 3 },
  trait: { width: 22, borderTopWidth: 2 },
  fiche: { borderRadius: 16, padding: 14, gap: 8 },
  nom: { fontSize: 19, fontFamily: POLICE_TITRE, flexShrink: 1 },
});
