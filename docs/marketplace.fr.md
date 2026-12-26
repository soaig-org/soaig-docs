---
title: "Marketplace de plugins pour API Gateway"
description: "Installez un plugin de Soaig sur toutes les gateways depuis le portail, sans redémarrage : un catalogue signé, sur GitHub. La communauté arrive avec la v1.0."
---

# Marketplace

La marketplace est un catalogue de plugins, dans un [dépôt Git](https://github.com/soaig-org/soaig-marketplace). Depuis la version 0.6.0, un
administrateur installe un plugin depuis ce catalogue sur toutes les gateways, sans redémarrage et sans construire d'image.

Les plugins officiels sont aussi dans l'image de la gateway : la marketplace sert à changer la version de l'un d'eux sans attendre la
prochaine version de Soaig.

!!! note "Prévu : ouverture à la communauté avec la v1.0"
    Le catalogue n'a que des plugins officiels pour l'instant. Il attend que l'interface des plugins soit stable, pour qu'une mise à jour de
    Soaig ne casse pas les plugins de la communauté.

## Installer un plugin

Mettez d'abord le control plane et **toutes les gateways** en 0.6.0 : une gateway plus ancienne refuse une configuration qui utilise un
plugin installé. Ouvrez ensuite la page [**Marketplace**](portal.md#installer-un-plugin) du portail, ou utilisez
l'[Admin API](admin-api.md) :

```bash
curl -X PUT http://localhost:8001/v1/installed-plugins/mock \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d '{}'
```

- **La version la plus récente qui fonctionne avec votre Soaig** est installée. Ajoutez `"version"` pour en choisir une autre, même plus
  ancienne.
- **Seul le control plane a besoin d'Internet.** Il télécharge le paquet, vérifie sa signature et le donne aux gateways, qui la vérifient
  de nouveau.
- **Le plugin installé remplace celui de l'image** qui porte le même nom. Il ne fait rien tant qu'un workspace, un service ou une route ne
  l'utilise pas.
- **Un plugin peut demander un Soaig plus récent.** `waf`, `data-mapper` et `pricing` demandent la 0.7.0. `geoip` et les versions les plus
  récentes de `response-cache` et `llm-cache` demandent la 0.8.0. Mettez toutes les gateways à jour avant d'en installer un.
- **`waf` et `data-mapper` apportent leur moteur** dans leur paquet, pour amd64 et arm64. Vous mettez donc aussi le moteur à jour sans
  nouvelle image.
- **Rien ne se met à jour sans vous.** Après une mise à jour de Soaig, regardez aussi les versions de vos plugins.
- **Un changement qui casserait une configuration est refusé**, et rien ne change.

`DELETE` sur la même adresse désinstalle le plugin : les gateways reprennent celui de leur image, si elle en a un. Un plugin qui
n'existerait plus est gardé tant qu'une configuration ou la liste d'un workspace le nomme.

Une gateway [sans control plane](deployment.md#sans-control-plane) utilise `soaigctl plugin install`, dans une image faite à partir de la
nôtre ou dans un volume.

## Utiliser un autre catalogue

| Réglage | Ce qu'il fait |
| --- | --- |
| `SOAIG_MARKETPLACE` | Sur le control plane : l'adresse de votre propre catalogue, ou un dossier qui le contient avec ses paquets, pour un réseau sans Internet. `off` n'installe rien |
| `SOAIG_MARKETPLACE_KEYS` | Sur le control plane et sur toutes les gateways : des fichiers avec les clés publiques des autres marketplaces auxquelles vous faites confiance |

!!! warning "Donnez d'abord la clé à toutes les gateways"
    Une gateway qui n'a pas la clé refuse toute nouvelle configuration dès qu'un tel plugin est installé. Toute personne qui a la clé privée
    peut exécuter du code dans vos gateways.

## Ajouter votre plugin

La marketplace s'ouvre à la communauté avec la v1.0. Le code d'un plugin reste dans le dépôt de son auteur, qui en garde la propriété et la
maintenance. Voici comment cela se passera :

1. **Écrivez-le** : créez un dépôt public depuis
   [soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template), avec des tests et une licence.
2. **Proposez-le** : ouvrez une pull request qui ajoute quelques lignes à `plugins.yaml`.
3. **Contrôles** : le paquet est construit depuis votre commit, et ses tests sont lancés.
4. **Relecture** : un mainteneur lit le code de chaque version, pas seulement de la première.
5. **Publication** : la marketplace signe le paquet et l'ajoute au catalogue.

```yaml
plugins:
  - name: hello
    repository: https://github.com/you/soaig-plugin-hello
    path: plugin
    license: Apache-2.0
    versions:
      - version: 0.1.0
        commit: "3f1c0de5b7a94e2286d0c1f8a97b3e5d4c6f7081"
```

Le commit est exact. Si vous modifiez votre dépôt, rien ne change pour les utilisateurs sans une nouvelle pull
request. Le [guide de la marketplace](https://github.com/soaig-org/soaig-marketplace/blob/main/CONTRIBUTING.md), en
anglais, détaille chaque étape et ce que la relecture refuse.

## Officiel ou communauté

| Niveau | Contrôle | Où vit le code | Pour en installer un |
| --- | --- | --- | --- |
| Officiel | Écrit et testé par l'équipe Soaig | Dépôts de `soaig-org` | Rien à faire |
| Communauté | Contrôles automatiques, puis un mainteneur lit chaque version | Dépôt de l'auteur | L'exploitant de la gateway accepte les plugins de la communauté |

!!! warning "Plugins de tiers"
    Soaig n'est pas responsable du code d'un plugin tiers, qui voit tout le trafic de la gateway. Ne
    l'installez que si vous faites confiance à son auteur.

La relecture réduit le risque, elle ne le supprime pas. Pour des données sensibles, préférez un cluster de gateways sans
plugin tiers.
