---
title: "Marketplace de plugins pour API Gateway"
description: "La marketplace de Soaig : un catalogue de plugins officiels et de la communauté sur GitHub, et comment ajouter le vôtre. Ouverture avec la v1.0."
---

# Marketplace

!!! note "Prévu : ouverture à la communauté avec la v1.0"
    Le catalogue attend que l'interface des plugins soit stable, pour qu'une mise à jour de Soaig ne
    casse pas les plugins de la communauté. Rien de cette page n'est encore disponible.

La marketplace est un dépôt Git qui contient une seule liste, `plugins.yaml` : les plugins officiels et ceux de la
communauté. Le code d'un plugin reste dans le dépôt de son auteur, qui en garde la propriété et la
maintenance.

## Ajouter votre plugin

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

## Installer un plugin

- **Trouver** : le portail d'admin et la ligne de commande lisent le même catalogue.
- **Installer** : le control plane télécharge le paquet, le vérifie et le transmet aux gateways, qui ne
  contactent jamais GitHub. Chaque gateway vérifie de nouveau la signature.
- **Votre propre catalogue** : une entreprise peut tenir une marketplace privée au même format.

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
