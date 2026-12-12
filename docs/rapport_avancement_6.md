# Rapport d'avancement n° 6 — PFA 08 : tuteur pédagogique intelligent

| | |
|---|---|
| Établissement | EMSI Casablanca |
| Projet | PFA 08 — Tuteur pédagogique intelligent (Python, noyau de 15 compétences) |
| Binôme | BAID Yahya, BOUKA WENN |
| Encadrant | Pr. Mohammed MESTARI |
| Jalon | S6 — correctifs de la surestimation de la maîtrise |
| Date | 7 décembre 2026 |
| Repères (commits) | protocole scellé `59cc427` ; correctif (a) `a8c4714` ; correctif (b) `eaa99f5` ; code d'évaluation `67c1812` ; résultats `01f0852` |

## 1. Problématique

Le rapport n° 5 a établi qu'aucune politique de recommandation ne mène l'apprenant simulé à la maîtrise. À 400 pas,
en état livré, P2 (R2 en S5) termine avec 0 à 1,5 compétence réellement maîtrisée (θ ≥ 0,9) et 10,7 à 14,2
« fausses maîtrises » sur 15. L'oracle maîtrise les 15 compétences.

La cause retenue : avec les a priori BKT de S5 (L0 = 0,2 ; T = 0,15 ; G = 0,15 ; S = 0,1), trois réussites
consécutives suffisent à dépasser le seuil de 0,95, quelle que soit la difficulté des exercices. Le tuteur conclut
donc à la maîtrise trop tôt.

**Question de S6.** Deux correctifs, pris séparément puis ensemble, réduisent-ils les fausses maîtrises (FM) et
augmentent-ils les compétences réellement maîtrisées (MR), sans casser les propriétés de la recommandation ?
- (a) **Preuve exigeante :** une compétence n'est maîtrisée qu'après au moins une réussite à difficulté ≥ 2.
- (b) **A priori plus prudents :** L0 = 0,1 ; T = 0,05 ; G = 0,3 ; S = 0,1.

Le correctif (c), le mode strict sur les arcs validés, attend la transcription des décisions de relecture des arcs.
Il n'a pas été implémenté.

## 2. Questions traitées

| | Question | Réponse courte | Section |
|---|---|---|---|
| Q1 | Les noms des politiques sont-ils compatibles avec la numérotation R1–R13 de l'expertise ? | Oui : R0, R1, R2 deviennent P0, P1, P2 partout (code, API, base) ; les anciens noms sont refusés | 5.1 |
| Q2 | Les correctifs ont-ils été jugés sur des données jamais vues ? | Oui : protocole scellé avant tout correctif, nouveaux scénarios, nouvelles graines | 5.2 |
| Q3 | Le correctif (a) réduit-il les fausses maîtrises ? | Non : **inefficace** pour P2 (ΔFM = 0, ΔMR = 0) | 5.5, 5.7 |
| Q4 | Le correctif (b) réduit-il les fausses maîtrises ? | En partie : **partiel** (−28 % de FM pour 50 % requis ; MR en hausse) | 5.5 |
| Q5 | (a) et (b) ensemble font-ils mieux que (b) seul ? | Non : K_ab donne exactement les mêmes résultats que K_b en analyse principale | 5.5 |
| Q6 | Les correctifs cassent-ils les propriétés de la recommandation ? | Non : veto G1–G6 respecté par les 4 configurations | 5.4 |
| Q7 | Pourquoi (a) n'a-t-il aucun effet ? | Post hoc : la règle est redondante avec les paliers de difficulté de P1 et P2 | 5.7 |
| Q8 | L'objectif du démonstrateur est-il atteint ? | Non : MR = 0,82 sur 15 au mieux, contre 15 sur 15 pour l'oracle | 5.5 |

## 3. Compte rendu et niveaux de preuve

| Résultat | Chiffre recalculable | Artefact (rejeu nécessaire) | Hypothèse restant à valider |
|---|---|---|---|
| Renommage R → P sans effet sur S5 | Sorties de `reports/s5/` identiques (SHA-256) | `scripts/run_recommandation.py`, `scripts/run_simulation.py` | Migration SQL testée sans PostgreSQL ici (7 tests PG ignorés) |
| Protocole scellé avant les correctifs | Ordre des commits `59cc427` < `a8c4714` < `eaa99f5` < `67c1812` | `git log` | — |
| Veto G1–G6 respecté | 100 % des recommandations, 4 configurations | `reports/s6/scenarios.csv` | — |
| (a) inefficace | ΔFM = 0 ; ΔMR = 0 | `reports/s6/resultats.json` | — |
| (b) partiel | ΔFM = −3,61 [−4,31 ; −2,92] ; ΔMR = +0,07 [+0,04 ; +0,11] | `reports/s6/resultats.json` | Validité de l'apprenant simulé |
| Redondance de (a) pour P1 et P2 (post hoc) | Prior max. après une réussite depuis m < 0,7 : 0,9433 (S5) ; 0,8812 (prudents) | `reports/s6/diagnostic_post_hoc.json` | — |
| Cause restante de la surestimation | Non chiffrée | — | Écart entre la maîtrise BKT et le critère θ ≥ 0,9 du simulateur |

## 4. Rappel du dispositif

- **Configurations :** K_ref (a priori S5, sans preuve), K_a (S5 + preuve), K_b (prudents, sans preuve), K_ab
  (prudents + preuve).
- **Apprenant simulé :** celui de S5, indépendant de BKT. Variante principale : G_SIM = 0,10 et S_SIM = 0,05.
  Variante de robustesse : G_SIM = 0,20 et S_SIM = 0,10.
- **Plan :** 3 profils × 100 apprenants × P0, P1, P2 × modes livre et strict, à 150 et 400 pas. L'oracle sert
  de contrôle de validité.
- **Analyse principale :** P2, état livré, 400 pas, 300 apprenants. Contrastes appariés par apprenant, intervalle
  par bootstrap (B = 2 000, graine 42) au niveau 98,33 % (Bonferroni, 3 contrastes).
- **Verdicts fixés d'avance :**
  - **efficace** : IC de ΔFM < 0 avec une baisse d'au moins 50 %, **et** IC de ΔMR > 0 ;
  - **partiel** : une seule des deux conditions ;
  - **inefficace** : aucune ;
  - **nuisible** : un IC entièrement défavorable.
- **Évaluation unique**, exécutée le 3 décembre 2026 (commit `67c1812`, 51 min). Aucun paramètre n'a été réajusté.

## 5. Travaux et résultats

### 5.1 Renommage des politiques et des propriétés

| S5 | Depuis S6 | Politique |
|---|---|---|
| R0 | P0 | Tirage uniforme d'un exercice candidat |
| R1 | P1 | Compétence de maîtrise la plus faible |
| R2 | P2 | Score besoin × préparation × diversité |

- **Où le renommage s'applique :** le code, l'API et la base. Le schéma SQL passe en v3, et un script de
  migration idempotent convertit les anciennes lignes.
- **Les anciens noms sont refusés :** l'API répond 422 à R0–R2.
- **Ce qui ne change pas :** les fichiers scellés et les sorties de S5 gardent R0–R2.
- **Propriétés globales :** P1–P6 de S5 deviennent G1–G6, à contenu identique, pour ne pas être confondues
  avec les politiques.
- **Où trouver la correspondance :** à la fin de `docs/journal_decisions.md`.

### 5.2 Protocole S6 scellé

`docs/protocole_s6.md`, `domain_model/scenarios_s6.yaml` et `configs/evaluation_s6.yaml` ont été scellés dans
un même commit (`59cc427`), **avant** l'implémentation des correctifs. Le protocole fixe trois éléments.

**Des instruments neufs :**
- scénarios de suivi SC01–SC06 ;
- scénarios de recommandation SC07–SC10.

Les scénarios de S5 ne servent pas en S6.

**Des graines neuves.** Pour l'apprenant i du profil k, g = 600 000 + 10 000 k + 3 i :
- θ initial ← `Random(g)` ;
- réponses ← `Random(g + 1)` ;
- choix de P0 ← `Random(g + 2)`.

**Les critères chiffrés du §4.**

Les résultats de scénarios connus dès le scellement sont listés dans `connu_avant_scellement`. Ils ne comptent
pas comme preuves.

**Deux défauts des graines de S5**, constatés en préparant le protocole. S5 n'est pas modifié ; ces défauts sont
consignés au journal.
1. Le θ initial et les réponses d'un même apprenant étaient tirés du même flux.
2. Le flux de P0 de l'apprenant i était le flux des réponses de l'apprenant i + 1.

L'espacement de 3 supprime ces deux réutilisations en S6.

### 5.3 Les deux correctifs

**(a) Règle de preuve** (`knowledge_tracing/regle_maitrise.py`).
- Maîtrisée = prior ≥ 0,95 **et** au moins une réussite à difficulté ≥ 2 sur la compétence.
- La probabilité BKT n'est pas modifiée : seule la décision change.
- La règle est utilisée partout où S5 utilisait le seuil : candidats, blocage strict, statut « termine »,
  indicateur FM.

**(b) A priori prudents** (`knowledge_tracing/configurations.py`). Ils ont été choisis par des critères
analytiques uniquement, sans exécuter le simulateur (protocole §3.2) :
- C1 : prior ≤ 0,35 après une réussite ;
- C2 : 5 à 6 réussites pour atteindre 0,95 ;
- C3 : G ≤ 0,3 et S ≤ 0,1 ;
- C4 : aucune valeur tirée du simulateur.

La valeur retenue donne 0,2875 après une réussite, 5 réussites pour atteindre 0,95, et 0,576 après l'alternance
J F J F J J. Les six combinaisons calculées pendant le choix sont rapportées au protocole.

**Écart déclaré avec le rapport n° 5.** Celui-ci annonçait une « transition plus faible ». Le correctif (b) modifie
**L0, T et G**, pas seulement T. Les conclusions sur (b) portent sur cette combinaison et ne s'attribuent à aucun
paramètre isolé.

**Note de cohérence sur les chiffres.**
- Rapport n° 5 : « 0,17 → 0,62 », c'est-à-dire la maîtrise après un premier échec (0,174), puis après une réussite
  (0,624).
- Protocole S6 : « 0,2 → 0,66 », une réussite depuis L0.

Les deux calculs sont exacts avec les a priori de S5 ; ils ne partent pas du même état.

Le démonstrateur (API) reste sur K_ref : l'adoption d'une configuration est une décision séparée (§8).

### 5.4 Scénarios SC01–SC10

**Partie A — suivi :** satisfait (✓) ou non (✗) ; maîtrise finale entre parenthèses.

| Scénario | K_ref | K_a | K_b | K_ab |
|---|---|---|---|---|
| SC01 Trois réussites faciles d'affilée | ✗ (0,990) | ✓ | ✓ (0,809) | ✓ |
| SC02 Une seule réussite | ✗ (0,66) | ✗ | ✓ (0,2875) | ✓ |
| SC03 Réponses contradictoires | ✗ (0,971) | ✗ | ✓ (0,576) | ✓ |
| SC04 Progression régulière jusqu'aux exercices difficiles | ✓ | ✓ | ✓ | ✓ |
| SC05 Débuts difficiles puis réussites soutenues | ✓ | ✓ | ✓ | ✓ |
| SC06 Uniquement des exercices faciles | ✗ | ✓ | ✗ | ✓ |

**Partie B — recommandation :** P1 et P2 donnent le même verdict dans chaque cas.

| Scénario | K_ref | K_a | K_b | K_ab |
|---|---|---|---|---|
| SC07 Conditions jamais vérifiées sur un exercice exigeant | ✗ (propose C06) | ✓ (C07) | ✗ (C06) | ✓ (C07) |
| SC08 Fin de noyau apparente, tests jamais vérifiés | ✗ (« termine ») | ✓ (C20, diff. 3) | ✗ (« termine ») | ✓ (C20, diff. 3) |
| SC09 Noyau entièrement acquis et vérifié | ✓ | ✓ | ✓ | ✓ |
| SC10 Échec à un exercice difficile sur les listes | ✓ | ✓ | ✓ | ✓ |

**Lecture.**
- Tous les résultats connus avant scellement ont été retrouvés. Sans cela, le script s'arrêtait avant toute
  simulation.
- Seuls les résultats inconnus au scellement ont valeur de preuve :
  - SC05 : toutes les configurations ;
  - SC07 et SC10 : toutes les configurations ;
  - SC08 : K_a et K_ab.
- Sur ces cas, les quatre configurations satisfont SC05 et SC10. Seules K_a et K_ab satisfont SC07 et SC08.
- **La règle (a) agit donc bien sur la décision quand la situation la sollicite.**
- **Veto G1–G6 :** respecté dans 100 % des recommandations par les quatre configurations.

### 5.5 Analyse principale (P2, livre, 400 pas, 300 apprenants, IC 98,33 %)

| Configuration | FM moyenne (sur 15) | MR moyenne (sur 15) | Arrêt prématuré |
|---|---|---|---|
| K_ref | 12,88 | 0,75 | 35 % |
| K_a | 12,88 | 0,75 | 35 % |
| K_b | 9,27 | 0,82 | 21 % |
| K_ab | 9,27 | 0,82 | 21 % |

| Contraste | ΔFM [IC 98,33 %] | Baisse relative | ΔMR [IC 98,33 %] | Verdict |
|---|---|---|---|---|
| K_a − K_ref | 0 [0 ; 0] | 0 % | 0 [0 ; 0] | **inefficace** |
| K_b − K_ref | −3,61 [−4,31 ; −2,92] | 28 % (< 50 % requis) | +0,07 [+0,04 ; +0,11] | **partiel** |
| K_ab − K_ref | −3,61 [−4,31 ; −2,92] | 28 % | +0,07 [+0,04 ; +0,11] | **partiel** |

**Objectif du démonstrateur** (FM ≤ 1, MR ≥ 10, arrêt prématuré ≤ 5 %) : **non atteint** par aucune
configuration. L'oracle maîtrise 15 compétences sur 15 à 400 pas, pour chaque profil et chaque variante.
Le simulateur permet donc la maîtrise : c'est le tuteur qui n'y mène pas.

### 5.6 Analyses secondaires (descriptives, IC 95 %, sans effet sur le verdict)

Contraste K_b − K_ref, P2, 300 apprenants :

| Sous-ensemble | ΔFM [IC 95 %] | ΔMR [IC 95 %] |
|---|---|---|
| Livre, 400 pas, simulateur principal | −3,61 [−4,18 ; −3,02] | +0,07 [+0,04 ; +0,11] |
| Livre, 400 pas, robustesse (G_SIM 0,20 ; S_SIM 0,10) | −4,63 [−5,39 ; −3,93] | +0,11 [+0,07 ; +0,15] |
| Livre, 150 pas | −4,32 [−4,85 ; −3,80] | −0,01 [−0,03 ; +0,01] |
| Strict, 400 pas | **+0,11 [+0,02 ; +0,22]** | +0,05 [+0,02 ; +0,08] |
| Strict, 150 pas | −3,75 [−4,11 ; −3,43] | +0,03 [+0,01 ; +0,06] |

**Par profil**, en livre à 400 pas : la baisse de FM se concentre sur les débutants.

| Profil | FM, K_ref → K_b | MR, K_ref → K_b |
|---|---|---|
| Débutant | 10,87 → 1,29 | 0 → 0 |
| Intermédiaire | 14,23 → 13,21 | 0,77 → 0,86 |
| Lacunaire | 13,53 → 13,30 | 1,47 → 1,60 |

**Lecture.**
- L'effet de (b) se retrouve avec l'apprenant plus bruité. Il n'est donc pas un simple effet de ressemblance
  avec le simulateur principal.
- En mode strict à 400 pas, en revanche, (b) augmente légèrement la FM.
- À 150 pas, la hausse de MR disparaît.
- Pour P0 et P1, la baisse de FM a le même signe (P0 : −3,17 ; P1 : −4,38). Les deux contrastes K_ab − K_a et
  K_ab − K_b sont dans `reports/s6/resultats.json`.

### 5.7 Diagnostic **post hoc** : pourquoi (a) n'a aucun effet pour P2

*Analyse ajoutée après lecture des résultats. Elle ne modifie aucun verdict.*

Fichiers : `evaluation/diagnostic_s6.py`, `scripts/diagnostic_s6_post_hoc.py`,
`reports/s6/diagnostic_post_hoc.json`.

**Constat.**
- K_a diffère de K_ref pour 30 à 57 % des apprenants **sous P0**.
- Elle ne diffère pour **aucun** apprenant sous P1 ou P2, quels que soient le mode, l'horizon et la variante.
- Même constat entre K_ab et K_b (P0 : 1 à 6 %).

**Cause vérifiée analytiquement.**
- P1 et P2 visent la difficulté 1 si m < 0,4, et au plus la difficulté 2 si m < 0,7.
- Une réussite depuis m < 0,7 porte le prior à au plus 0,9433 (a priori S5) ou 0,8812 (a priori prudents). Ces
  deux valeurs sont sous 0,95.
- Le seuil n'est donc franchi qu'après une réussite à difficulté ≥ 2 : la preuve exigée par (a) est toujours déjà
  acquise.
- **Pour P1 et P2, la règle (a) est redondante avec les paliers de difficulté.** Elle n'agit que sous P0, qui
  ignore ces paliers, et dans les situations construites des scénarios (§5.4).

Le diagnostic vérifie aussi que l'absence d'effet n'est pas un défaut d'implémentation : la règle agit dans
SC01, SC06, SC07 et SC08.

### 5.8 Lecture descriptive du mode strict (**post hoc**)

*Lecture faite après les résultats. Ce n'est **pas** une évaluation du correctif (c), qui porte sur les arcs
validés et n'est pas implémenté.*

Le rapport n° 5 proposait comme mécanisme possible les recommandations « hors de portée » de l'apprenant
(prérequis non acquis). Les données de S6, en mode strict avec K_b (P2, 400 pas), vont contre cette piste comme
explication suffisante :
- les recommandations hors de portée y sont presque nulles : 1,6 % (débutants), 0 % (intermédiaires) et 0,4 %
  (lacunaires) ;
- les débutants terminent pourtant avec MR = 0 et FM = 14,93.

En mode livre, la forte baisse de FM des débutants sous K_b (10,87 → 1,29) s'accompagne de 80 % de
recommandations hors de portée (92 % sous K_ref). Cette baisse ne traduit donc pas un meilleur apprentissage.

L'hypothèse qui reste, **non testée**, est un écart de définition. La maîtrise BKT au seuil de 0,95 ne correspond
pas au critère θ ≥ 0,9 de l'apprenant simulé. Elle demanderait un protocole propre.

## 6. Suites données aux points ouverts du rapport n° 5

| Point | Référence | État | Où le trouver |
|---|---|---|---|
| PV de rejeu signé par BAID Yahya | Expertise S4, R2 | Traité | PV remis séparément [date à compléter] ; procédure dans `docs/rejeu.md` |
| Protocole de collecte de traces Python réelles | R11 | Traité | [référence du document à compléter] |
| Grilles de relecture des arcs et des exercices remplies par l'encadrant | R8 | Traité | Décisions reçues ; **à transcrire** dans les colonnes `decision_encadrant`, `motif_ou_desaccord` et `date_decision` de `docs/grille_relecture_arcs.csv` et `docs/grille_relecture_exercices.csv`, encore vides dans le dépôt |
| Réponses de l'encadrant aux 4 questions du rapport n° 5 | — | Traité | [à reporter au journal des décisions] |

## 7. Ce que S6 montre / ne montre pas

**S6 montre :**
- un protocole scellé avant tout correctif, exécuté une seule fois, avec des verdicts fixés d'avance et
  rapportés tels quels ;
- que (b) réduit les fausses maîtrises de P2 de 28 % et augmente un peu la maîtrise réelle (+0,07 compétence),
  en état livré à 400 pas, résultat retrouvé avec un apprenant plus bruité ;
- que (a) change la décision dans les situations qui la sollicitent, mais ne change rien pour P2, par redondance
  avec les paliers de difficulté (post hoc) ;
- que les deux correctifs respectent les propriétés G1–G6 ;
- que le renommage R → P n'a modifié aucune sortie de S5.

**S6 ne montre pas :**
- une efficacité pédagogique : l'apprenant reste simulé ;
- que (b) suffit : le tuteur reste loin de l'oracle (MR 0,82 contre 15) ;
- l'effet de chaque paramètre de (b) pris isolément ;
- la cause restante de la surestimation (§5.8, hypothèse non testée) ;
- quoi que ce soit sur le correctif (c).

## 8. Limites

- **Apprenant simulé :** les conclusions dépendent de son modèle (logistique, apprentissage par adéquation et
  préparation). Seules des traces réelles (R11) permettront de calibrer BKT.
- **Seuil de 50 % :** fixé a priori. Avec un autre seuil, le verdict de (b) pourrait changer. Il n'a pas été
  modifié.
- **Grandeurs non comparables :** FM et MR comptent sur le noyau de 15 compétences. Un FM faible peut venir d'un
  tuteur qui ne conclut jamais, et non d'un tuteur exact (cas des débutants en mode livre, §5.8).
- **Analyses post hoc :** §5.7 et §5.8. Elles orientent la suite mais ne prouvent rien.
- **Tests non exécutés ici :** les 7 tests PostgreSQL n'ont pas tourné sur ce poste (Docker indisponible), y
  compris le test de la migration R → P.

## 9. Questions à l'encadrant

1. **Correctif (a).** Il est inutile pour P1 et P2 mais correct sur les scénarios. Faut-il le garder comme garde-fou
   (P0, cas construits), ou le retirer pour simplifier ?
2. **Démonstrateur.** Faut-il faire passer l'API de K_ref à K_b, malgré un verdict seulement « partiel », ou rester
   sur K_ref jusqu'à un correctif efficace ?
3. **Écart de définition.** Validez-vous un protocole S7 scellé, avec de nouvelles graines, consacré à l'écart
   entre la maîtrise BKT et le critère θ ≥ 0,9 du simulateur (§5.8) ?
4. **Correctif (c).** Vos décisions sur les arcs étant rendues, pouvons-nous l'implémenter et l'évaluer sur un
   nouveau protocole scellé, après transcription des grilles ?

## 10. Prochaines étapes

| Semaine | Travaux | Critère de réception |
|---|---|---|
| S7 | Transcrire les décisions des grilles (R8) dans le dépôt ; reporter les réponses de l'encadrant au journal ; exécuter les 7 tests PostgreSQL | Colonnes de décision remplies et datées ; 133 tests passent, 0 ignoré |
| S7 | Rédiger et sceller le protocole S7 : correctif (c) et/ou écart de définition, selon les réponses aux questions 3 et 4 | Commit de scellement antérieur à tout code de correctif ; nouvelles graines ; critères chiffrés |
| S8 | Implémenter puis évaluer une seule fois sur le protocole S7 | Sorties de S5 et S6 identiques (SHA-256) ; verdicts rapportés tels quels |
| S8 | Préparer la collecte de traces selon le protocole R11 | Calendrier et consentements prêts ; aucune donnée collectée avant accord |

**Reproduire S6 :**
- `python scripts/evaluer_s6.py --processus N`, environ 51 min ;
- `python scripts/diagnostic_s6_post_hoc.py`, pour le diagnostic post hoc.

Les commandes sont détaillées dans le README.
