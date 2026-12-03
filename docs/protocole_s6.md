# Protocole scellé — S6 : correctifs de la surestimation de la maîtrise

Date de scellement : 3 décembre 2026, **avant toute implémentation des correctifs** (a) et (b).
Ce document, `domain_model/scenarios_s6.yaml` et `configs/evaluation_s6.yaml` sont scellés ensemble, dans un
même commit. Rien n'y sera modifié au vu des résultats. Toute dérogation ira dans un nouveau fichier daté et dans
`docs/journal_decisions.md`, et l'analyse concernée sera marquée « post hoc » dans le code, le rapport et le journal.
Les noms des politiques sont ceux de S6 : P0, P1, P2 (R0, R1, R2 en S5).

## 1. Question et constat de départ

En S5, P0, P1 et P2 respectent les scénarios de contrôle (1, 8 et 10 sur 10). Face à l'apprenant simulé, aucune
ne mène pourtant à la maîtrise : à 400 pas, en état livré, P2 termine avec 0 à 1,5 compétence réellement maîtrisée
(θ ≥ 0,9) et 10,7 à 14,2 « fausses maîtrises » sur 15, alors que l'oracle maîtrise les 15 compétences en 230 à
350 pas (médiane par profil, `reports/s5/simulation_400.json`).

Cause identifiée : avec les a priori Python de S5 (L0 = 0,2 ; T = 0,15 ; G = 0,15 ; S = 0,1), une réussite fait
passer la maîtrise de 0,2 à 0,66 (prior suivant), et trois réussites consécutives suffisent à dépasser 0,95,
quelle que soit la difficulté des exercices. Le tuteur conclut donc à la maîtrise et passe à autre chose bien avant
que l'apprenant ait réellement appris.

**Question de S6.** Deux correctifs, pris séparément puis ensemble, réduisent-ils les fausses maîtrises et
augmentent-ils le nombre de compétences réellement maîtrisées, sans casser les propriétés de la recommandation ?

## 2. Instruments d'évaluation (nouveaux)

| Instrument | Contenu | Rôle |
|---|---|---|
| Scénarios de suivi SC01–SC06 | Suites de réponses depuis L0 ; statut de maîtrise attendu | Décrire le comportement du suivi ; SC04 et SC05 vérifient que le tuteur finit par conclure |
| Scénarios de recommandation SC07–SC10 | Maîtrises données, preuves, historique ; attentes d'un enseignant | Vérifier les décisions là où la règle de preuve intervient |
| Propriétés globales G1–G6 | Contenu identique à P1–P6 de S5 (renommées pour ne pas être confondues avec les politiques) | Veto de non-régression |
| Simulation | Apprenant de S5 (modèle logistique indépendant de BKT), **graines nouvelles** | Critère principal |

Les scénarios S1–S8 de S5 ne servent pas en S6. Ils restent scellés, et ils donnent la maîtrise sans historique
de preuves : la règle (a) changerait leur sens.

**Transparence sur les scénarios.** Plusieurs résultats de la partie A sont connus dès le scellement. Les uns se
déduisent des définitions : la règle de preuve, et les critères C1–C4 qui fixent (b). Les autres viennent des
calculs faits pour choisir (b) : SC03 reprend la suite « alternance » du §3.2. Ces résultats sont listés, pour
chaque configuration, dans le champ `connu_avant_scellement`. Ils seront rapportés mais **ne compteront pas comme
des preuves**. Sont inconnus au scellement : SC05 pour toutes les configurations, SC07 et SC10 pour toutes,
SC08 pour K_a et K_ab. En partie B, la maîtrise est donnée : K_b s'y comporte comme K_ref, et K_ab comme K_a.

## 3. Configurations comparées

Tout le reste est identique à S5 et figé : politiques, paliers de difficulté, poids des arcs, diversité, seuil de
maîtrise 0,95, banque de contrôle, référentiel, état livré du graphe (aucun arc validé).

| Code | A priori BKT | Règle de preuve (a) |
|---|---|---|
| K_ref | S5 : L0 = 0,2 ; T = 0,15 ; G = 0,15 ; S = 0,1 | non |
| K_a | S5 | oui |
| K_b | prudents : L0 = 0,1 ; T = 0,05 ; G = 0,3 ; S = 0,1 | non |
| K_ab | prudents | oui |

### 3.1 Correctif (a) : preuve sur un exercice exigeant

Une compétence est **maîtrisée** si, et seulement si :
- sa probabilité de maîtrise (prior BKT, avant la prochaine réponse) est ≥ 0,95 ;
- **et**, avec la règle (a), l'historique de l'apprenant contient au moins **une** réponse juste à un exercice de
  cette compétence de difficulté **≥ 2**, à n'importe quel moment.

La règle ne modifie pas la probabilité BKT : elle ne change que la décision « maîtrisée ». Cette décision est
utilisée partout où S5 utilisait le seuil : filtrage des candidats, blocage par les prérequis en mode strict,
statut « termine », propriétés G2 et G3, et indicateur de fausse maîtrise de la simulation (§4.1).

### 3.2 Correctif (b) : a priori plus prudents, fixés sans le simulateur

Les valeurs ont été choisies **uniquement** par les critères analytiques suivants, calculés à la main sur
l'équation de mise à jour BKT (`knowledge_tracing/etat.py`), sans exécuter le simulateur ni les scénarios S6 :

| Critère | Énoncé | S5 |
|---|---|---|
| C1 | Prior après **une** réussite depuis L0 ≤ 0,35 | 0,66 |
| C2 | Nombre de réussites consécutives depuis L0 pour atteindre 0,95 : **5 ou 6**. Au moins 5 : plus exigeant que la règle « 3 réussites d'affilée » des Skill Builders d'ASSISTments, à laquelle S5 équivaut. Au plus 6 : le tuteur doit pouvoir conclure | 3 |
| C3 | G ≤ 0,3 et S ≤ 0,1 (bornes usuelles ; la grille de S3 plafonnait G à 0,3), donc 1 − S > G : une réussite reste un indice de maîtrise | G = 0,15 ; S = 0,1 |
| C4 | Aucune valeur tirée du simulateur (G_SIM, S_SIM) ni d'un ajustement sur ASSISTments (décision de S1) | — |

Sens des changements : L0 baisse parce que le public visé débute. T baisse : on suppose moins d'apprentissage
par tentative. G monte parce qu'avec des tests automatiques et un retour immédiat, on peut réussir par essais et
erreurs sans maîtriser. S ne change pas.

Combinaisons essayées (toutes celles calculées pendant le choix, rapportées ici) :

| L0 | T | G | S | Prior après 1 réussite | Réussites pour 0,95 | Alternance J F J F J J (prior final) | C1–C3 |
|---|---|---|---|---|---|---|---|
| 0,2 | 0,15 | 0,15 | 0,1 | 0,66 | 3 | 0,971 | non (S5) |
| 0,1 | 0,1 | 0,3 | 0,1 | 0,325 | 4 | 0,751 | non (C2) |
| **0,1** | **0,05** | **0,3** | **0,1** | **0,2875** | **5** | **0,576** | **oui, retenue** |
| 0,1 | 0,1 | 0,25 | 0,1 | 0,357 | 4 | 0,816 | non (C1, C2) |
| 0,15 | 0,1 | 0,3 | 0,1 | 0,412 | 4 | 0,763 | non (C1, C2) |
| 0,1 | 0,08 | 0,3 | 0,15 | 0,300 | 5 | 0,726 | non (C3) |

### 3.3 Hors du périmètre de S6

Le correctif (c), le mode strict sur les arcs validés, attend la relecture des arcs par l'encadrant ; il n'est pas
implémenté. Le démonstrateur (API) garde la configuration K_ref tant que l'évaluation n'est pas conclue.
L'adoption éventuelle d'une configuration fera l'objet d'une décision séparée, datée, prise selon les critères du §5.

## 4. Simulation

### 4.1 Plan

- **Configurations :** les 4 configurations × P0, P1, P2 × 2 modes (livre, strict) × 3 profils (débutant,
  intermédiaire, lacunaire) × 100 apprenants. L'oracle est rejoué comme contrôle de validité du simulateur ; il
  ne dépend pas de la configuration.
- **Appariement :** pour un apprenant donné, toutes les configurations et politiques partent du même θ initial et
  utilisent les mêmes tirages de réponses.
- **Horizon principal : 400 pas, fixé ici avant toute donnée S6.** En S5, 400 pas était une analyse post hoc ;
  l'oracle de S5 y atteint le noyau dans 100 % des cas. Le résultat à 150 pas est rapporté à titre secondaire.
- **Indicateurs par apprenant, en fin d'horizon :**
  - **MR** : compétences du noyau réellement maîtrisées (θ ≥ 0,9), de 0 à 15 ;
  - **FM** : compétences du noyau que le **tuteur déclare maîtrisées**, selon la règle de la configuration, alors
    que θ < 0,9. Avec (a), FM utilise la règle de preuve ; en S5, FM n'utilisait que le seuil.
  - Secondaires : taux d'arrêt prématuré, taux de recommandations sur une compétence déjà à θ ≥ 0,9, taux de
    réussite, pas où tout le noyau est atteint.
- **Simulateur :** le simulateur de S5, avec G_SIM = 0,10 et S_SIM = 0,05. Il sera paramétré par la
  configuration, ses valeurs par défaut restant celles de S5 ; on vérifiera que les sorties de S5 restent
  identiques à l'octet près, empreintes SHA-256 à l'appui.
- **Robustesse (secondaire) :** variante d'apprenant plus bruitée, G_SIM = 0,20 et S_SIM = 0,10, mêmes graines.
  Si (b) améliorait les résultats seulement parce qu'il ressemble au simulateur principal, cela se verrait ici.

### 4.2 Graines (nouvelles)

Pour l'apprenant i (0 à 99) du profil k (0 à 2), on pose g = 600 000 + 10 000 k + 3 i :
- θ initial tiré avec `Random(g)` ;
- réponses tirées avec `Random(g + 1)` ;
- choix de P0 tiré avec `Random(g + 2)`.

Ces graines sont disjointes de celles de S5 (0 à 2 100). Le bootstrap utilise la graine 42.

**Deux défauts de S5 constatés en préparant ce protocole.** S5 n'est pas modifié ; ces défauts sont consignés dans
le journal.
1. Le θ initial et les réponses d'un même apprenant étaient tirés du même flux, `Random(graine)`.
2. Le flux des choix de P0 de l'apprenant i (`graine + 1`) était le flux des réponses de l'apprenant i + 1.

L'espacement de 3 entre apprenants supprime les deux réutilisations en S6.

## 5. Critères de décision (chiffrés, fixés avant les résultats)

**Analyse principale :** P2, état livré, 400 pas, simulateur principal, les 300 apprenants regroupés.
On estime trois contrastes appariés par apprenant : K_a − K_ref, K_b − K_ref et K_ab − K_ref, sur ΔFM et ΔMR.
- Estimation directe : moyenne des différences par apprenant.
- Intervalle : percentile par bootstrap sur les apprenants, B = 2 000, graine 42, au niveau **98,33 %**
  (Bonferroni pour 3 contrastes).

**Verdict de chaque correctif :**

| Verdict | Condition |
|---|---|
| **Efficace** | ΔFM : IC entièrement < 0 **et** baisse relative ≥ 50 % de la FM moyenne de K_ref ; **et** ΔMR : IC entièrement > 0 |
| **Partiel** | Une seule des deux conditions (FM ou MR) est remplie |
| **Inefficace** | Aucune des deux conditions n'est remplie, et rien n'est nuisible |
| **Nuisible** | IC de ΔMR entièrement < 0, ou IC de ΔFM entièrement > 0 |

**Veto de non-régression :** sur SC07–SC10, P1 et P2 respectent G1–G6 dans 100 % des recommandations, pour
chaque configuration. Un correctif qui viole ce veto ne peut pas être jugé efficace, quel que soit son effet en
simulation.

**Objectif du démonstrateur**, rapporté mais non requis pour le verdict : FM moyenne ≤ 1, MR moyenne ≥ 10 sur 15,
arrêt prématuré ≤ 5 % (P2, livre, 400 pas).

**Analyses secondaires**, descriptives, intervalles à 95 % : chaque profil séparément, mode strict, P0 et P1,
150 pas, contrastes K_ab − K_a et K_ab − K_b, variante de robustesse, scénarios SC01–SC10 par configuration
(en séparant les résultats connus d'avance). Elles ne changent pas le verdict.

**Lecture d'un résultat négatif :** il sera rapporté tel quel. Aucun paramètre ne sera réajusté pour l'améliorer.
Une nouvelle proposition demandera un nouveau protocole daté, avec de nouvelles graines.

## 6. Ordre des travaux

1. Scellement : commit de ce document, de `scenarios_s6.yaml` et de `configs/evaluation_s6.yaml`, sans code de
   correctif.
2. Correctif (a) : implémentation et tests unitaires, sans exécuter l'évaluation.
3. Correctif (b) : implémentation et tests unitaires, sans exécuter l'évaluation.
4. Évaluation unique sur ce protocole : (a), (b), (a)+(b), puis rapport et entrée au journal.

## 7. Ce que S6 ne revendique pas

Comme en S5, aucune efficacité pédagogique n'est revendiquée. La simulation compare des règles de décision face
à un apprenant artificiel dont le modèle reste une hypothèse. Seules des traces Python réelles, collectées avec
consentement, permettront de calibrer BKT et d'étudier l'effet sur l'apprentissage.
