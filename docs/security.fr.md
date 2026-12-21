---
title: "Sécurité de la gateway : mTLS, images signées"
description: "La sécurité de Soaig : plans séparés, mTLS, jetons hachés, images signées, et comment signaler une vulnérabilité."
---

# Sécurité

!!! note "Objectifs de conception"
    Les mesures ci-dessous sont des critères d'acceptation de la v1.0. Les coffres ne sont pas
    encore construits, le journal d'audit arrive avec la prochaine version, et rien n'a été audité par un tiers.

## Dès la conception

- **Plans séparés** : les gateways exposées à Internet ne servent jamais l'Admin API.
- **Les gateways appellent, on ne les appelle pas** : chacune ouvre sa connexion vers le control plane, en
  mTLS avec son propre certificat. Aucun port d'administration n'y est ouvert.
- **Configuration signée** : une gateway refuse un snapshot dont la signature n'est pas valide.
- **Jetons affichés une seule fois** : seul le hash d'un jeton d'API est gardé. Son préfixe `soaig_` permet
  aux détecteurs de secrets de le repérer dans un dépôt.
- **Secrets par référence** : les configurations pointent vers un coffre au lieu de contenir les secrets,
  qui sont masqués dans les journaux.
- **Journal d'audit** : chaque changement de configuration est enregistré avec son auteur.

## Livraison

Le workflow de publication signe les images avec cosign, et les publie avec leur SBOM et leur provenance. Les
dépendances sont épinglées et mises à jour par Dependabot. Les conteneurs tournent sans privilèges root, et acceptent
un système de fichiers en lecture seule.

## Limite connue

LuaJIT n'isole pas la mémoire des plugins entre eux. Un environnement restreint évite les accidents, pas
le code hostile : un plugin chargé dans la gateway doit être de confiance.

## Signaler une vulnérabilité

N'ouvrez pas d'issue publique. Utilisez le
[signalement privé de soaig-core](https://github.com/soaig-org/soaig-core/security/advisories/new) sur GitHub.
