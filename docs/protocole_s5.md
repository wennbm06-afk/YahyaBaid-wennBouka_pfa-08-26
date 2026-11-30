# Protocole scellé — S5 (recommandation R4 de l'expertise S4)

Date de scellement : 30 novembre 2026. Ce document fixe, avant toute expérience de S5, les décisions
qui ne pourront plus être modifiées au vu des résultats. Toute dérogation sera consignée dans
`docs/journal_decisions.md` avec sa date et son motif.

## 1. Suivi des connaissances

| Décision | Contenu figé |
|---|---|
| Comparateurs | K0a (repère), K0b (référence officielle), K1 BKT, K2 DKT |
| Configuration DKT | Taille d'état 128, taux 0,003, dropout 0,2, fenêtres de 200 événements, patience 3 (S4) |
| Critère principal | Log-loss de validation pour toute sélection ; AUC et log-loss de test pour la comparaison |
| Statut du test ASSISTments | **Déjà consulté** (S3 pour K0/BKT, S4 pour DKT). Il ne sert plus à aucune décision. |
| Analyses de S5 sur ASSISTments | Ablations (ordre, fenêtres) sur la **validation** uniquement ; métriques par commande et par apprenant publiées à titre descriptif, sans changement du critère principal |
| Test neuf | Uniquement sur un corpus indépendant (autre édition ASSISTments ou traces Python), avec partition et protocole figés et datés avant toute exécution |

## 2. Recommandation

| Décision | Contenu figé |
|---|---|
| Politiques comparées | R0 aléatoire parmi les exercices accessibles ; R1 maîtrise la plus faible ; R2 score combinant besoin, préparation par les prérequis, adéquation de difficulté et diversité |
| Modèle de maîtrise du démonstrateur | BKT, a priori Python (L0 = 0,2 ; T = 0,15 ; G = 0,15 ; S = 0,1) ; aucun paramètre ASSISTments transféré |
| Seuil de maîtrise | 0,95 |
| Critères d'évaluation | Scénarios S1 à S8 et propriétés P1 à P6 de `domain_model/scenarios_recommandation.yaml`, versionnés dans un commit antérieur à l'implémentation des politiques |
| Évaluation complémentaire | Simulation d'apprenants par un modèle génératif **différent de BKT** (décrit dans `src/pfa08/recommendation/simulation.py`), publiée à titre descriptif ; elle ne mesure pas un bénéfice pédagogique réel |
| Banque | Métadonnées synthétiques de contrôle (45 exercices) pour la logique ; banque réelle de 6 exercices en attente de relecture (R8) |

## 3. Ce que S5 ne revendique pas

Aucune efficacité pédagogique n'est revendiquée. Les scénarios vérifient la conformité des décisions
à des attentes écrites à l'avance ; la simulation compare des politiques sur un apprenant artificiel.
L'efficacité ne pourra être étudiée qu'avec des traces Python collectées avec consentement (R11).
