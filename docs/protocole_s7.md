# Protocole S7 — décision de maîtrise définie hors du score BKT

> **Protocole scellé le 16/12/2026** (S8, étape A5 ; action critique E4 de l'expertise S7), avec
> `backend/configs/evaluation_s7.yaml`, dans un commit qui ne contient aucun code de la nouvelle règle.
> Les 7 valeurs proposées par le binôme (paramètres de la phase 1, grille de la phase 2, graines, graine du
> bootstrap, marge de non-infériorité, critère de stabilité, seuil de V3) ont été validées par le binôme le même
> jour, avant le scellement (journal du 16/12/2026). Rien n'est modifié au vu des résultats ; toute dérogation
> va dans un nouveau fichier daté et dans `docs/journal_decisions.md`, et l'analyse concernée est marquée
> « post hoc ».

## 1. Constat de départ et question

Évaluation S6 (protocole scellé au commit `59cc427`, `reports/s6/resultats.json`), sous P2, état livré, 400 pas,
300 apprenants simulés :

| Configuration | FM moyen (sur 15) | MR moyen (sur 15) | Verdict S6 |
|---|---|---|---|
| K_ref (a priori S5, seuil 0,95) | 12,88 | 0,75 | référence |
| K_a (+ preuve à difficulté ≥ 2) | 12,88 | 0,75 | inefficace |
| K_b (a priori prudents) | 9,27 | 0,82 | partiel |

Le diagnostic post hoc de S6 a montré que la règle (a) est redondante avec les paliers de difficulté sous P1 et
P2. Dans les deux cas, la décision « maîtrisée » reste un seuil sur l'estimation BKT, et cette estimation
conclut trop tôt.

Arbitrage de l'encadrant (expertise S6, Q3, journal du 16/12/2026) : protocole scellé ; maîtrise définie **hors
du score BKT** ; règle à paramètres fixes, puis paramètres à règle fixe, puis interactions ; modèle de
**réussites espacées à difficulté contrôlée** ; θ réservé à l'évaluation.

**Question de S7.** Une décision de maîtrise fondée sur des réussites espacées à difficulté contrôlée, qui
n'utilise pas l'estimation BKT, réduit-elle les fausses maîtrises et améliore-t-elle la précision de la
décision, sans réduire la maîtrise réelle atteinte, par rapport au seuil BKT de K_ref ?

## 2. Définitions

### 2.1 Vérité (évaluation seulement)

Une compétence c est **réellement maîtrisée** si θ_c ≥ 0,9, θ étant la compétence latente de l'apprenant simulé
(seuil de S5 et S6, inchangé). θ n'est lu que par l'évaluation : le tuteur ne le reçoit jamais (§2.4).

### 2.2 Règles de décision comparées

- **D_BKT** (référence) : c est déclarée maîtrisée si l'estimation BKT (prior, avant la prochaine réponse) est
  ≥ 0,95. C'est la règle de K_ref en S5 et S6.
- **D_E(n, d, e)** (règle candidate) : c est déclarée maîtrisée si, et seulement si :
  1. l'apprenant a au moins **n** réussites sur des exercices de c de difficulté **≥ d** ;
  2. ces réussites sont **espacées** : entre deux réussites comptées, au moins **e** pas (tentatives de
     l'apprenant, toutes compétences confondues) ; on compte de façon gloutonne, de la plus ancienne à la plus
     récente ;
  3. la **dernière** tentative sur c à difficulté ≥ d est une réussite (un échec récent retire la déclaration).

  D_E n'utilise que l'historique (exercice, réussite, rang de la tentative) et la difficulté documentée des
  exercices : ni estimation BKT, ni θ.

**Paramètres fixés pour la phase 1 : n = 3, d = 2, e = 5.** Ils sont choisis sans le simulateur :
- n = 3 : le nombre de réussites du critère « 3 réussites d'affilée » des Skill Builders d'ASSISTments, rendu
  plus exigeant par la difficulté et l'espacement ;
- d = 2 : dans la banque, la difficulté 1 correspond à une application directe ; une réussite à ce niveau ne
  suffit pas à conclure (même raisonnement que la règle (a) de S6) ;
- e = 5 : au moins quatre autres tentatives entre deux réussites comptées, pour qu'une série de réussites
  massées sur la même notion ne suffise pas.

### 2.3 Ce que la règle change, et ce qu'elle ne change pas

La décision D remplace le seuil partout où S6 l'utilisait : filtrage des candidats, blocage par les prérequis
en mode strict, statut « termine ». L'estimation BKT reste calculée et sert encore à la difficulté cible
(paliers 0,4 et 0,7) et au score de P2 : seule la **décision** sort de BKT. Politiques, paliers, poids des
arcs, diversité, banque de contrôle et référentiel sont ceux de S6, inchangés.

### 2.4 Invariant : θ n'est jamais utilisé par le tuteur

Le tuteur ne reçoit de l'apprenant simulé que (exercice, réussite). Un test, écrit après le scellement et avant
la campagne, vérifie que le recommandeur et la règle D_E produisent les mêmes décisions quand θ est remplacé
par n'importe quelle autre valeur, à réponses identiques.

## 3. Mesures

Pour chaque apprenant, en fin d'horizon, sur les 15 compétences du noyau, on croise la décision du tuteur et la
vérité :

| | Réellement maîtrisée (θ ≥ 0,9) | Non maîtrisée (θ < 0,9) |
|---|---|---|
| **Déclarée maîtrisée** | TP | FP |
| **Non déclarée** | FN | TN |

- **FM** = FP (fausses maîtrises, même définition qu'en S6) ; **MR** = TP + FN (maîtrise réelle, comme en S6) ;
- **précision** = ΣTP / Σ(TP + FP) ; **rappel** = ΣTP / Σ(TP + FN) ; **spécificité** = ΣTN / Σ(TN + FP) ;
  **exactitude** = Σ(TP + TN) / Σ15. Les sommes portent sur les apprenants de la population analysée
  (rapport de sommes : il reste défini quand un apprenant n'a aucune déclaration) ;
- secondaires : taux d'arrêt prématuré, taux de recommandations sur une compétence déjà à θ ≥ 0,9, taux de
  réussite, premier pas où tout le noyau est atteint (θ), premier pas « termine » (décision).

## 4. Plan en quatre phases

Toutes les phases sont exécutées dans **une seule campagne**, quel que soit le résultat de la phase 1 : aucune
phase n'est déclenchée ni annulée au vu d'un résultat.

| Phase | Ce qui varie | Ce qui est fixé | Statut |
|---|---|---|---|
| 1. Règle à paramètres fixes | D_BKT contre D_E(3, 2, 5) | a priori K_ref, P2, état livré, 400 pas, simulateur principal | **principale** (verdict) |
| 2. Paramètres à règle fixe | D_E sur la grille n ∈ {2, 3, 4}, d ∈ {2, 3}, e ∈ {1, 5, 10} (18 points, dont celui de la phase 1) | comme la phase 1 | secondaire (sensibilité) |
| 3. Interactions | règle {D_BKT, D_E(3, 2, 5)} × politique {P0, P1, P2} × a priori {K_ref, K_b} × simulateur {principal, robustesse} ; chaque profil séparément | état livré, 400 pas | secondaire |
| 4. Effet du graphe | règle {D_BKT, D_E(3, 2, 5)} × graphe {livré, strict historique, arcs obligatoires validés} | a priori K_ref, P2, 400 pas, simulateur principal | secondaire, descriptive |

Phase 4 : « arcs obligatoires validés » utilise les décisions de l'encadrant de `docs/grille_relecture_arcs_r8.csv`
présentes au **scellement**. S'il n'y en a aucune, cette modalité est identique à l'état livré et elle est
déclarée « non applicable ». Le simulateur suppose vrais les arcs obligatoires (préparation) : un avantage du
mode strict y serait en partie construit par hypothèse. La phase 4 ne donne donc lieu à aucun verdict.

Horizon secondaire : 150 pas, pour la phase 1 seulement.

## 5. Population simulée et graines

- Simulateur de S5 et S6, inchangé : principal G_SIM = 0,10, S_SIM = 0,05 ; robustesse G_SIM = 0,20, S_SIM = 0,10.
- Profils : débutant, intermédiaire, lacunaire ; **100 apprenants par profil** (comme S6).
- **Graines nouvelles** : apprenant i du profil k : g = 700 000 + 10 000 k + 3 i ; θ initial tiré avec
  `Random(g)`, réponses avec `Random(g + 1)`, choix de P0 avec `Random(g + 2)`. Plages disjointes de S5
  (0 à 2 100) et de S6 (600 000 à 620 299).
- Appariement : pour un apprenant, toutes les règles et modalités partent du même θ initial et utilisent les
  mêmes flux aléatoires.

## 6. Inférence

- **Famille principale déclarée** : les 3 contrastes de la phase 1, D_E(3, 2, 5) − D_BKT, sur **ΔFM**,
  **Δprécision** et **ΔMR**. Intervalles au niveau **98,33 %** (Bonferroni, 1 − 0,05 / 3).
- **Bootstrap stratifié par profil** : à chaque tirage, 100 apprenants sont tirés avec remise **dans chaque
  profil** ; les contrastes appariés sont recalculés sur les 300 apprenants tirés. B = 2 000 tirages ;
  graine du bootstrap **2027** (nouvelle : S6 utilisait 42). Intervalles par percentiles.
  Pour la précision, le contraste est la différence des rapports de sommes, recalculée à chaque tirage.
- Estimation ponctuelle : valeur sur l'échantillon complet (estimation directe, non la moyenne bootstrap).
- **Analyses secondaires** (phases 2 à 4, horizon 150, mesures secondaires) : intervalles à 95 %, sans
  correction, **descriptifs** : ils ne changent pas le verdict.

## 7. Verdicts fixés à l'avance (phase 1)

Marge de non-infériorité sur MR : **0,5 compétence** (sur 15).

| Verdict | Condition |
|---|---|
| **Efficace** | IC de ΔFM entièrement < 0 **et** IC de Δprécision entièrement > 0 **et** borne inférieure de l'IC de ΔMR > −0,5 |
| **Partiel** | IC de ΔFM entièrement < 0, mais une des deux autres conditions n'est pas remplie, et rien n'est nuisible |
| **Inefficace** | IC de ΔFM non entièrement < 0, et rien n'est nuisible |
| **Nuisible** | IC de ΔFM entièrement > 0, **ou** borne supérieure de l'IC de ΔMR < −0,5 |

**Veto de non-régression** (comme S6) : sur les scénarios SC07–SC10, P1 et P2 respectent G1–G6 dans 100 % des
recommandations avec D_E(3, 2, 5). Un veto violé interdit le verdict « efficace ».

**Lecture des phases secondaires**, fixée elle aussi :
- phase 2 : on rapporte, pour chacun des 18 points, ΔFM, Δprécision et ΔMR contre D_BKT ; la règle est dite
  « stable » si l'IC à 95 % de ΔFM est entièrement < 0 pour au moins 15 des 18 points ;
- phase 3 : une **interaction qualitative** est signalée si, dans une strate (politique, a priori, simulateur ou
  profil), l'IC à 95 % de ΔFM est entièrement > 0 alors que le contraste principal est < 0 ;
- phase 4 : description seulement.

Le démonstrateur reste sur K_ref quel que soit le verdict : changer sa règle est une décision séparée de
l'encadrant.

## 8. Règles d'arrêt et contrôles de validité

Avant toute lecture des résultats, la campagne vérifie, dans cet ordre :

| Contrôle | Condition | Si elle échoue |
|---|---|---|
| V1 — non-régression | D_BKT, rejouée sur les graines de S6 (K_ref, P2, livré, 400 pas, simulateur principal), redonne à l'identique, apprenant par apprenant, `faux_maitrises_fin` et `maitrisees_fin` de `reports/s6/simulations.csv` (moyennes 12,8767 et 0,7467) | arrêt : aucun résultat S7 n'est lu ; correction journalisée, puis campagne relancée en entier |
| V2 — invariant θ | le test du §2.4 passe | arrêt, même traitement |
| V3 — validité du simulateur | l'oracle atteint tout le noyau pour au moins 95 % des apprenants à 400 pas | arrêt : le simulateur ne permet pas de conclure ; rapporté tel quel |

Autres règles :
- la campagne est exécutée **une seule fois**, d'un bloc, sans regard intermédiaire sur les résultats ;
- interruption technique (panne, coupure) : relance intégrale avec les mêmes graines, journalisée ; les
  résultats partiels ne sont pas lus ;
- durée estimée **≈ 35 min** sur 2 processus, par proportion avec S6 (22 500 simulations en ≈ 50 min) ; non
  mesurée ;
  la campagne n'est lancée qu'avec l'accord du binôme ;
- un résultat négatif est rapporté tel quel. Aucun paramètre n'est réajusté ; une nouvelle proposition demande
  un nouveau protocole daté, avec de nouvelles graines.

## 9. Registre des analyses

Toute analyse absente de ce registre est marquée « post hoc » dans le code, le rapport et le journal.

| Id | Phase | Population | Comparaison | Mesures | Statut |
|---|---|---|---|---|---|
| S7-P | 1 | 300 apprenants, P2, livré, 400 pas, principal, a priori K_ref | D_E(3, 2, 5) − D_BKT | ΔFM, Δprécision, ΔMR | principale (verdict, IC 98,33 %) |
| S7-S1 | 1 | idem | idem | Δrappel, Δspécificité, Δexactitude, mesures secondaires du §3 | secondaire |
| S7-S2 | 1 | idem, 150 pas | idem | ΔFM, Δprécision, ΔMR | secondaire |
| S7-S3 | 1 | chaque profil (100) | idem | ΔFM, Δprécision, ΔMR | secondaire |
| S7-S4 | 2 | comme S7-P | chaque point de la grille − D_BKT | ΔFM, Δprécision, ΔMR | secondaire (stabilité) |
| S7-S5 | 3 | chaque strate politique × a priori × simulateur | D_E(3, 2, 5) − D_BKT | ΔFM, Δprécision, ΔMR | secondaire (interactions) |
| S7-S6 | 4 | chaque graphe | D_E(3, 2, 5) − D_BKT, et graphe − livré à règle fixe | FM, précision, MR, arrêt prématuré | descriptive |
| S7-V | — | contrôles V1 à V3 | — | — | préalable |

Taille de la campagne : 45 combinaisons (règle et paramètres, a priori, politique, graphe, simulateur) à 400 pas
et 2 à 150 pas (S7-S2), × 300 apprenants, soit 14 100 simulations, plus le rejeu V1 de S6 (300) et l'oracle
(300 par simulateur, soit 600). Phase 4 sans arc validé : 2 combinaisons de moins.

## 10. Ordre des travaux

1. Validation du projet par le binôme, avec les 7 valeurs proposées (fait le 16/12/2026).
2. Scellement (16/12/2026) : commit de ce document et de `backend/configs/evaluation_s7.yaml`, sans code de règle.
3. Implémentation de D_E, des mesures du §3 et du bootstrap stratifié ; tests unitaires (dont l'invariant du
   §2.4), sans exécuter la campagne.
4. Campagne unique, avec l'accord du binôme sur sa durée (étape C1 de `docs/suivi_s8.md`) ; rapport et journal.

## 11. Ce que S7 ne revendique pas

Aucune efficacité pédagogique. La simulation compare des règles de décision face à un apprenant artificiel dont
le modèle reste une hypothèse ; un test réussi par un apprenant simulé n'est pas un élève. Seules des traces
réelles, recueillies selon le protocole R11 après validation formelle, permettront d'aller plus loin.
