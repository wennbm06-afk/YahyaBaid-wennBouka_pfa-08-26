---
doc_id: proc_c01_ordre_de_reparation
title: "Procédure - Réception du véhicule et rédaction d'un ordre de réparation"
family: commun
doc_type: procedure
access_groups: [atelier_auto, atelier_moto, chef_atelier]
---

# PROC-C-01 - Réception et ordre de réparation

Version 1.0 - Atelier MaintiDoc (fictif). Ce document sert de modèle au brouillon de ticket préparé
par l'assistant (outil create_ticket).

## 1. Contenu obligatoire d'un ordre de réparation

| Champ | Exemple |
|---|---|
| Identifiant véhicule | VEH-A-001 |
| Famille et modèle | Voiture - Jeep Compass |
| Kilométrage | 84 200 km |
| Symptômes décrits par le client | Voyant moteur orange fixe depuis 2 jours |
| Constat atelier | Voyant fixe, aucun autre voyant, code P0301 relevé |
| Sources consultées | PROC-V-03 p. 1 ; OBD-01 |
| Travaux proposés | Contrôle bobine et bougie cylindre 1 |
| Urgence | Normale / Prioritaire / Immobilisation |
| Rédacteur et validateur | Technicien, chef d'atelier |

## 2. Niveaux d'urgence

- **Immobilisation** : voyant rouge de sécurité (pression d'huile, freinage, température), fuite de liquide de frein, défaut de freinage ou de direction.
- **Prioritaire** : voyant orange avec changement de comportement, ABS en défaut.
- **Normale** : entretien programmé, voyant orange sans symptôme.

## 3. Règles

- Ne pas créer d'ordre en double : vérifier d'abord les ordres ouverts du véhicule.
- Ne pas recopier de données personnelles du client dans la description technique.
- Joindre les photos utiles (tableau de bord, pièce), sans plaque d'immatriculation lisible.
