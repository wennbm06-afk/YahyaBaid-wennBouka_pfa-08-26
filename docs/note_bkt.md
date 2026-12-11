# Note mathématique — BKT, convention prior/posterior (R5)

## 1. Paramètres (par compétence k)

| Symbole | Signification | Borne d'estimation |
|---|---|---|
| L0 | probabilité de maîtrise avant la première opportunité | [0,01 ; 0,99] |
| T | probabilité de passer de « non maîtrisé » à « maîtrisé » entre deux opportunités | [0,01 ; 0,60] |
| G | probabilité de répondre juste sans maîtriser (devinette) | [0,01 ; g_max] |
| S | probabilité de se tromper en maîtrisant (glissement) | [0,01 ; s_max] |

Hypothèse : pas d'oubli. g_max = s_max ∈ {0,3 ; 0,5}, choisi sur l'ensemble de validation.

## 2. Convention unique

- L_t^- : maîtrise **avant** d'observer C_t (prior). L_1^- = L0.
- Prédiction, calculée **avant** toute utilisation de C_t : p_t = L_t^-(1 − S) + (1 − L_t^-) G
- Posterior (Bayes) :
  - si C_t = 1 : L_t^+ = L_t^-(1 − S) / p_t
  - si C_t = 0 : L_t^+ = L_t^- S / [L_t^- S + (1 − L_t^-)(1 − G)]
- Transition : L_{t+1}^- = L_t^+ + (1 − L_t^+) T

Le score évalué (AUC, log-loss, Brier) est p_t. Il ne dépend que de C_1 … C_{t−1}.

## 3. Exemples calculés à la main (L0 = 0,3 ; T = 0,1 ; G = 0,2 ; S = 0,1)

**Séquence A = (1, 0, 1)**

| t | C_t | L_t^- | p_t | L_t^+ |
|---|---|---|---|---|
| 1 | 1 | 0,300000 | 0,3×0,9 + 0,7×0,2 = 0,410000 | 0,27 / 0,41 = 0,658537 |
| 2 | 0 | 0,658537 + 0,341463×0,1 = 0,692683 | 0,684878 | 0,069268 / 0,315122 = 0,219814 |
| 3 | 1 | 0,297833 | 0,408483 | 0,656207 |

**Séquence B = (0, 0, 1, 1)**

| t | C_t | L_t^- | p_t | L_t^+ |
|---|---|---|---|---|
| 1 | 0 | 0,300000 | 0,410000 | 0,03 / 0,59 = 0,050847 |
| 2 | 0 | 0,145763 | 0,302034 | 0,020884 |
| 3 | 1 | 0,118796 | 0,283157 | 0,377586 |
| 4 | 1 | 0,439827 | 0,507879 | 0,779407 |

Ces valeurs sont reproduites à 10⁻⁶ près par `backend/tests/test_bkt.py`.

## 4. Contrôles de non-fuite

1. `test_causalite_prediction_independante_de_la_reponse_courante` : on inverse C_t et toutes les réponses suivantes ; p_1 … p_t doivent rester identiques (50 séquences aléatoires).
2. `test_version_vectorisee_identique_a_la_reference` : la version vectorisée utilisée à l'entraînement donne les mêmes p_t que la version pas à pas.
3. `test_estimation_retrouve_des_parametres_simules` : sur 800 séquences simulées, l'estimation retrouve T, G, S à ±0,05.
