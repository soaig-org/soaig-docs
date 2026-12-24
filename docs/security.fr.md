---
title: "Sécurité de la gateway : mTLS, images signées"
description: "La sécurité de Soaig : plans séparés, mTLS, jetons hachés, images signées, et comment signaler une vulnérabilité."
---

# Sécurité

!!! note "Objectifs de conception"
    Les mesures ci-dessous sont des critères d'acceptation de la v1.0. Les coffres ne sont pas
    encore construits, et rien n'a été audité par un tiers.

## Dès la conception

- **Plans séparés** : les gateways exposées à Internet ne servent jamais l'Admin API.
- **Les gateways appellent, on ne les appelle pas** : chacune ouvre sa connexion vers le control plane, en
  mTLS avec son propre certificat. Aucun port d'administration n'y est ouvert.
- **Gateways volées refusées** : une fois son certificat [révoqué](deployment.md#refuser-une-gateway-volee), une gateway ne
  reçoit plus rien.
- **Configuration signée** : une gateway refuse un snapshot dont la signature n'est pas valide.
- **Jetons affichés une seule fois** : seul le hash d'un jeton d'API est gardé. Son préfixe `soaig_` permet
  aux détecteurs de secrets de le repérer dans un dépôt.
- **Projets séparés** : les gateways d'un [cluster](deployment.md#separer-les-projets) ne reçoivent que ses workspaces, et
  un certificat ou un compte Kubernetes prouve leur nom.
- **Hôtes réservés** : un administrateur [choisit les hôtes d'un workspace](admin-api.md#reserver-des-hotes-a-un-workspace),
  et les routes des autres ne peuvent pas les utiliser.
- **Clés des fournisseurs de LLM et des comptes SaaS dans des fichiers** : elles restent dans la gateway, jamais dans la configuration.
- **Journal d'audit** : chaque changement de configuration est enregistré avec son auteur.

## Livraison

Le workflow de publication signe les images avec cosign, et les publie avec leur SBOM et leur provenance. Les
dépendances sont épinglées et mises à jour par Dependabot. Les conteneurs tournent sans privilèges root, et acceptent
un système de fichiers en lecture seule.

## Limites connues

**Les secrets dans la configuration.** Un secret écrit dans les réglages d'un plugin, comme un en-tête `Authorization`
pour `http-log`, est gardé tel quel. Toute personne qui peut lire la configuration peut le lire. Donnez à ces secrets le
moins de droits possible. Plus tard, une configuration pointera vers un coffre à la place.

**Les workspaces partagent les routes.** Tant qu'un administrateur n'a pas
[réservé des hôtes à un workspace](admin-api.md#reserver-des-hotes-a-un-workspace), un `editor` peut créer une route qui
prend le trafic d'un autre sur les mêmes gateways. Donnez une liste d'hôtes à chaque workspace, ou placez les projets dans
des [clusters](deployment.md#separer-les-projets).

**Les plugins ne sont pas isolés.**
LuaJIT n'isole pas la mémoire des plugins entre eux. Un environnement restreint évite les accidents, pas
le code hostile : un plugin chargé dans la gateway doit être de confiance.

## Signaler une vulnérabilité

N'ouvrez pas d'issue publique. Utilisez le
[signalement privé de soaig-core](https://github.com/soaig-org/soaig-core/security/advisories/new) sur GitHub.
