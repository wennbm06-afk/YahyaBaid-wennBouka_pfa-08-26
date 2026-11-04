---
doc_id: proc_m04_voyant_injection_moto
title: "Procédure atelier - Témoin d'injection PGM-FI (MIL) orange sur scooter et moto Honda"
family: moto
model: "Honda PCX125, SH150i, SH300i, MSX125 (injection PGM-FI)"
doc_type: procedure
access_groups: [atelier_moto, chef_atelier]
---

# PROC-M-04 - Témoin d'injection PGM-FI

Version 2.0 - Atelier MaintiDoc (fictif).

## 1. Reconnaître le témoin

Sur les deux-roues Honda à injection, le témoin d'anomalie du système **PGM-FI** est orange et
représente en général un moteur. Il ressemble au témoin moteur d'une Jeep, mais **la lecture des
défauts est différente** : ne pas appliquer telle quelle la procédure voiture PROC-V-03.

## 2. Comportement décrit par les manuels

| Situation | Conduite à tenir | Source |
|---|---|---|
| S'allume quelques secondes à la mise du contact (coupe-circuit sur RUN), puis s'éteint | Autotest normal | Manuel SH300 (2011) ; manuel PCX125 2023, p. 40 |
| S'allume à un autre moment, en roulant | Réduire la vitesse et faire contrôler par un atelier Honda dès que possible | Manuel SH300 (2011) ; manuel PCX125 2023, p. 126-127 |
| Clignote | Selon le modèle : ratés d'allumage, ou affichage d'un code défaut à l'atelier. Vérifier la signification exacte dans le manuel du modèle | Manuels des modèles |
| Moteur qui cale, ne démarre pas ou perd de la puissance | Ne pas insister, faire remorquer | - |

## 3. Lecture des défauts à l'atelier

1. Relever l'état du témoin et les circonstances (démarrage, chaud, froid, pluie).
2. Selon le modèle et l'année : outil de diagnostic du constructeur sur la prise de diagnostic, ou lecture des clignotements selon la méthode du manuel d'atelier.
3. Les deux-roues récents conformes Euro 5 ont un diagnostic embarqué, mais la prise et l'outil diffèrent de ceux des voitures : **un lecteur OBD voiture ne convient pas toujours**.
4. Contrôler d'abord connecteurs, batterie (une tension faible peut provoquer des défauts), capteurs et faisceau.
5. Noter le code et la méthode de lecture dans l'historique.

## 4. Démarrage impossible sans témoin d'injection

Vérifier d'abord les sécurités de démarrage : coupe-circuit, béquille latérale, levier de frein
(scooters) ou embrayage (MSX125), Smart Key (SH150i) : voir PROC-M-07.
