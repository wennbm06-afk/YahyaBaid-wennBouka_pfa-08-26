# Test du parcours apprenant, de bout en bout (étape 5, 11/12/2026)

Rôle : vérifier, dans un vrai navigateur, que l'interface apprenant (`frontend/`) et l'API (`backend/`) forment
une application utilisable : pseudonyme, exercice recommandé, soumission, mise à jour de la maîtrise,
progression. Les valeurs ci-dessous sont celles observées, pas des valeurs attendues recopiées.
Jalon : construction de l'application, étape 5 (journal du 11/12/2026).

## Conditions

| Élément | Valeur |
| --- | --- |
| Version testée | `a206b34` (étape 5) ; le 12/12/2026, la même avec la route d'aperçu (`GET /recommandations/{id}/apercu`), mêmes 11 résultats ; puis l'interface refaite (« carnet de progression »), avec un contrôle de plus (7 bis) : 12 sur 12 |
| Machine | Windows 11, Python 3.14.5, Node.js 24.11.0 |
| Backend | `uvicorn --app-dir backend/src pfa08.api.app:app`, stockage en mémoire, configuration K_ref (a priori de S5), politique par défaut P2 |
| Interface | `npm run dev` (Vite, http://localhost:5173) |
| Navigateur | Microsoft Edge 158 sans fenêtre, piloté par le protocole DevTools : clics et saisie clavier réels, captures d'écran à chaque étape |
| Apprenant | pseudonyme neuf à chaque passage (`renard-44` le 11/12, `renard-45` puis `renard-53` le 12/12), donc aucun historique |

Le pilotage par script rend le test rejouable à l'identique. Il ne remplace pas un essai à la main par le
binôme, prévu lors de la démonstration.

## Déroulé et résultats observés

| # | Action | Attendu | Observé | Verdict |
| --- | --- | --- | --- | --- |
| 1 | Ouvrir http://localhost:5173 | Accueil, un seul champ (pseudonyme) | Un seul champ, aucune autre donnée demandée | OK |
| 2 | Saisir « Jean Dupont », « Commencer » | Refus, message, on reste sur l'accueil | « De 3 à 32 caractères : lettres sans accent, chiffres, « - » ou « _ ». » | OK |
| 3 | Saisir « renard-44 », « Commencer » | Écran exercice avec l'exercice recommandé | `EX-C05-01` (C05 · Structures conditionnelles, difficulté 1), énoncé, éditeur, justification P2 : besoin 0,80 × préparation 0,20 × diversité 1,00 = 0,16 | OK |
| 4 | Chercher les tests et la solution dans le HTML de la page | Absents | Ni `assert` ni `def signe` dans la page | OK |
| 5 | Soumettre `x = 1` | « Pas encore », maîtrise de C05 en baisse | « Pas encore » ; maîtrise de C05 : 17 % ; réussite prévue avant la réponse : 30 % | OK |
| 6 | Soumettre la solution de référence de `EX-C05-01` | « Réussi ! », maîtrise en hausse | « Réussi ! », « Tous les tests passent » ; maîtrise de C05 : 62 % ; réussite prévue : 28 % | OK |
| 7 | « Exercice suivant » | Nouvelle recommandation | `EX-C05-01` → `EX-C12-01` (C12, prérequis C05 désormais à 62 %) | OK |
| 7 bis | Sur l'écran d'exercice suivant, comparer C05 dans la justification et dans le résultat précédent (ajouté avec la refonte) | Même pourcentage | 62 % et 62 % (avant correctif : 63 % dans la justification) | OK |
| 8 | Onglet « Progression » | Carte et barre par compétence du noyau, justification ; seul l'aperçu de recommandation est appelé | carte de 15 compétences et 15 barres ; C05 à 62 % « en cours », les 14 autres à 20 % « non travaillée (valeur a priori) » ; 0 compétence maîtrisée sur 15 ; 2 réponses soumises ; appels réseau observés (12/12) : `GET /competences`, `GET /etat/renard-45`, `GET /recommandations/renard-45/apercu` | OK |
| 9 | Comparer C05 dans la barre et dans la justification | Même pourcentage | 62 % et 62 % (après correctif ; avant : 62 % et 63 %) | OK |
| 10 | Recharger la page | Pseudonyme conservé | pseudonyme toujours connu, on reste sur la progression | OK |
| 11 | Arrêter l'API, ouvrir l'écran exercice | Message clair et bouton de relance | « API injoignable à http://127.0.0.1:8000 : le backend est-il lancé ? » et « Réessayer » | OK |

Aucune erreur dans la console du navigateur pendant les étapes 1 à 10, sauf une fois : au premier passage sur
l'interface refaite, une exception JavaScript non interceptée a été signalée (« Uncaught », sans détail, le script
ne relevait alors que ce mot). Elle ne s'est pas reproduite sur les quatre passages suivants, faits avec le relevé
détaillé (message, fichier, pile). Cause non établie ; une hypothèse est le rechargement à chaud de Vite, des
fichiers ayant été modifiés pendant que la page était ouverte. Aucun contrôle n'a échoué lors de ce passage.

Les valeurs des étapes 5 à 7 sont identiques à celles obtenues en appelant directement l'API (même suite
d'appels, autre pseudonyme) : maîtrise de C05 de 0,1743 après l'échec puis de 0,6250 après la réussite,
exercice suivant `EX-C12-01`.

## Captures d'écran (12/12/2026, interface « carnet de progression »)

| Étape | Capture |
| --- | --- |
| 1. Accueil | [01_accueil.png](captures/01_accueil.png) |
| 2. Pseudonyme refusé | [02_pseudonyme_refuse.png](captures/02_pseudonyme_refuse.png) |
| 3. Exercice recommandé et justification | [03_exercice_recommande.png](captures/03_exercice_recommande.png) |
| 5. Réponse fausse | [04_reponse_fausse.png](captures/04_reponse_fausse.png) |
| 6. Réponse juste | [05_reponse_juste.png](captures/05_reponse_juste.png) |
| 7. Exercice suivant | [06_exercice_suivant.png](captures/06_exercice_suivant.png) |
| 8-9. Progression | [07_progression.png](captures/07_progression.png) |
| 11. API arrêtée | [08_backend_arrete.png](captures/08_backend_arrete.png) |

## Défaut trouvé et corrigé

**Double arrondi (étape 9).** Sur l'écran de progression, C05 apparaissait à 62 % dans sa barre et à 63 % dans
la justification. La justification produite par `recommendation/politiques.py` (logique S5, non modifiée)
arrondit les maîtrises à 4 décimales : 0,62496 devient 0,6250, affiché 63 %. L'état renvoie la valeur exacte,
affichée 62 %. Correctif côté interface uniquement : sur l'écran de progression, la carte de justification
affiche la maîtrise de l'état quand elle est connue (`CarteJustification`, propriété `maitrisesExactes`).
Le même écart existait sur l'écran d'exercice (C05 à 63 % dans la justification de C12, 62 % dans le résultat) :
corrigé lors de la refonte, l'écran d'exercice lisant désormais aussi `GET /etat` (contrôle 7 bis).
Le produit « besoin × préparation × diversité » garde les valeurs de la justification, qui sont celles du calcul.

## Ce qui n'est pas couvert

- Le stockage PostgreSQL : le test tourne avec le stockage en mémoire.
- Un apprenant qui maîtrise tout le noyau : la banque ne compte que 6 exercices réels (C05, C07, C08, C09,
  C12, C16) : 9 compétences du noyau sur 15 n'ont aucun exercice ; l'écran « parcours terminé » n'a donc pas été atteint.
- Un dépassement de temps du bac à sable : prévu par l'interface (message dédié), non provoqué ici.
- D'autres navigateurs qu'Edge (même moteur que Chrome) ; Firefox non essayé.
