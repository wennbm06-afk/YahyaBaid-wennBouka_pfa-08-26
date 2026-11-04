# Rapport de relecture des documents synthétiques

Relecture du 03/11/2026, après passage de Dacia à Jeep et de la CB125F aux SH150i et SH300i.
Sources consultées : manuel Jeep Compass 2026 (édition Canada, français), manuel Honda PCX125 2023,
manuel Honda SH300/SH300A (2011, espagnol, réf. 35KTW600), sommaire du manuel SH125i/SH150i.
Cette relecture ne remplace pas celle d'un mécanicien : voir les sections 3 et 4.

## 1. Points vérifiés dans les manuels officiels

| Document | Point | Source |
|---|---|---|
| PROC-V-02, V-04, V-05, V-06 | Couleur et nom des témoins Jeep : freinage rouge (p. 108), charge batterie rouge (p. 109), température rouge (p. 109), pression d'huile rouge (p. 110), ABS jaune (p. 111) | Manuel Compass 2026 |
| PROC-V-03 | Témoin « d'entretien requis ou d'anomalie du moteur » (p. 112) ; diagnostic embarqué et cybersécurité OBD II (p. 117) | Manuel Compass 2026 |
| PROC-V-05 | Témoin jaune distinct de bas niveau de liquide de refroidissement (p. 112) | Manuel Compass 2026 |
| PROC-V-07 | Témoin TPMS jaune (p. 113), chapitre détaillé p. 202 | Manuel Compass 2026 |
| PROC-V-08 | Système d'arrêt et de démarrage (p. 134) ; témoins vert et jaune (p. 113, 115) | Manuel Compass 2026 |
| PROC-V-09 | Témoins 4WD Low et blocage (p. 114), avertissement 4x4 (p. 113) | Manuel Compass 2026 |
| PROC-M-03 | SH300A : ABS éteint au-delà de 10 km/h, réinitialisation, freinage combiné, DOT 4 | Manuel SH300 2011 |
| PROC-M-03 | PCX125 : ABS vers 10 km/h, roue avant seule (WW125A), freinage combiné (WW125) | Manuel PCX125 2023, p. 11, 12, 43 |
| PROC-M-04 | PGM-FI : allumage bref au contact ; en roulant, réduire la vitesse et consulter | Manuel SH300 2011 ; PCX125 p. 40, 126-127 |
| PROC-M-05 | SH300 : courroie contrôlée tous les 12 000 km ; filtre à air de carter de courroie | Manuel SH300 2011 |
| PROC-M-07 | Scooters : levier de frein arrière + béquille relevée, poignée fermée, 5 s / 10 s | Manuel SH300 2011 ; PCX125 p. 73-74 |
| GUIDE-C-02 | SH300 : jauge de température, zone rouge = arrêter le moteur | Manuel SH300 2011 |

## 2. Corrections faites lors du changement de modèles

- Toutes les valeurs propres à la CB125F (flèche de chaîne 20 à 30 mm, JASO MA 10W-30, voyant clignotant = ratés) ont été **retirées** : elles ne s'appliquent ni aux SH ni à la MSX125.
- PROC-M-02 ne concerne plus que la MSX125, seule moto à chaîne du corpus.
- Ajout de PROC-V-09 (4x4), propre aux Jeep.

## 3. Non vérifié : à contrôler dans les manuels ou par un mécanicien

1. PROC-V-03 : consigne exacte de Jeep quand le témoin moteur **clignote** (le chapitre détaillé n'a pas pu être lu).
2. PROC-V-03 : comportement de la passerelle de sécurité Jeep avec un lecteur OBD générique (lecture permise, effacement bloqué ?).
3. PROC-V-07 : signification exacte du témoin TPMS qui clignote puis reste fixe (manuel Compass p. 202).
4. PROC-V-08 : présence d'une batterie auxiliaire Stop/Start sur le Wrangler JL de la flotte.
5. PROC-V-09 : modes 4x4 exacts (temps partiel, Selec-Trac, Active Drive) selon la version du Wrangler et du Compass ; procédure de remorquage à plat.
6. PROC-V-01 : méthode de réinitialisation de l'indicateur de vidange sur Compass, Renegade et Wrangler.
7. PROC-M-03 : présence de l'ABS et comportement du témoin sur le SH150i 2024 et la MSX125.
8. PROC-M-04 : signification d'un témoin PGM-FI clignotant sur SH150i, SH300i et MSX125.
9. PROC-M-07 : Smart Key et HSTC sur SH150i 2024 (cités d'après le sommaire du manuel SH125i/SH150i).
10. PROC-M-01 : norme d'huile recommandée pour chaque scooter.
11. Correspondance entre manuels nord-américains et Jeep de marché marocain (motorisations, équipements).

## 4. Grille de relecture pour un professionnel (15 minutes)

Pour chaque procédure : (a) une étape est-elle dangereuse ou manquante ? (b) une valeur est-elle
fausse pour les véhicules du corpus ? (c) un terme d'atelier sonne-t-il faux ? Noter les réponses
dans un tableau doc_id / remarque / correction proposée, puis reporter les corrections dans les
fichiers `.md` et relancer `python scripts/build_docs.py`.
