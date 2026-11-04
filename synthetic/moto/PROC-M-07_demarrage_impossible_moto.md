---
doc_id: proc_m07_demarrage_impossible_moto
title: "Procédure atelier - Scooter ou moto Honda qui ne démarre pas : sécurités, Smart Key et batterie"
family: moto
model: "Honda PCX125, SH150i, SH300i, MSX125"
doc_type: procedure
access_groups: [atelier_moto, chef_atelier]
---

# PROC-M-07 - Démarrage impossible sur deux-roues

Version 2.0 - Atelier MaintiDoc (fictif). Beaucoup de « pannes » de démarrage viennent des
sécurités de démarrage : les vérifier avant tout démontage.

## 1. Arbre de vérification

| Vérification | Scooters PCX125, SH150i, SH300i | Moto MSX125 |
|---|---|---|
| Coupe-circuit moteur (guidon droit) | Position RUN | Position RUN |
| Levier à actionner | Démarreur actif seulement **levier de frein arrière (gauche) serré** et béquille latérale relevée (PCX125 p. 74 ; SH300 2011) | Point mort (témoin N vert) ou embrayage tiré |
| Béquille latérale | Démarrage impossible béquille sortie ; le moteur se coupe si on la déplie moteur tournant (PCX125 p. 73 ; SH300 2011) | Coupe le moteur avec une vitesse engagée (selon le manuel) |
| Poignée d'accélérateur | Fermée au démarrage : le SH300 ne démarre pas poignée grande ouverte | Fermée |
| Bouton de démarreur | SH300 : ne pas appuyer plus de 5 s, attendre environ 10 s avant de réessayer | Idem, selon le manuel |
| Clé | SH150i : système Honda Smart Key, la clé doit être à portée et sa pile en bon état | Clé classique |
| Arrêt au ralenti (Idling Stop) | PCX125 et SH150i : le moteur s'arrête normalement à l'arrêt ; témoin clignotant = arrêt par le système, redémarrage en tournant la poignée (PCX125 p. 69-70) | Sans objet |
| Batterie | Démarreur faible ou cliquetis : contrôler la tension | Idem |

## 2. Témoins qui ne sont pas des anomalies

- **N vert** : point mort engagé (MSX125 uniquement ; n'existe pas sur un scooter).
- **Témoin de contrôle de couple (HSTC)** sur SH150i : il signale l'intervention ou la désactivation du système de contrôle de couple sélectionnable Honda (manuel SH125i/SH150i).
- **Témoin Idling Stop** : fonctionnement normal du système d'arrêt au ralenti.

## 3. Batterie

Batterie au repos : environ 12,6 V si elle est chargée (indicatif). Sous 12 V, la recharger avec
un chargeur adapté avant tout autre diagnostic. Un deux-roues peu utilisé peut décharger sa
batterie en quelques semaines.

## 4. Si sécurités et batterie sont correctes

Contrôler le témoin d'injection (PROC-M-04), la présence de carburant et l'allumage (PROC-M-06).
