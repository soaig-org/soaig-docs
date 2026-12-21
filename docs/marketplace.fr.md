---
title: "Marketplace de plugins pour API Gateway"
description: "La marketplace de Soaig : un catalogue de plugins de la communauté hébergé sur GitHub, ouvert avec la v1.0."
---

# Marketplace

!!! note "Ouverture avec la v1.0"
    Le catalogue attend que l'interface des plugins soit stable, pour qu'une mise à jour de Soaig ne
    casse pas les plugins de la communauté.

La marketplace est un dépôt Git qui contient un fichier catalogue, `marketplace.json`. Chaque entrée
pointe vers le dépôt de l'auteur, qui garde la propriété et la maintenance de son plugin.

## Comment elle fonctionnera

- **Publier** : créez un dépôt depuis
  [soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template), posez un tag de version, puis
  ouvrez une pull request qui ajoute le plugin au catalogue.
- **Trouver** : cette page, le portail d'admin et la ligne de commande lisent le même catalogue.
- **Installer** : le plugin est épinglé à un commit précis. Le control plane le télécharge, le vérifie et
  le transmet aux gateways, qui ne contactent jamais GitHub.
- **Votre propre catalogue** : une entreprise peut tenir une marketplace privée au même format.

## Niveaux de confiance

| Niveau | Contrôle | Où vit le code |
| --- | --- | --- |
| Officiel | Relu et testé par l'équipe Soaig | `soaig-core`, livré dans l'image |
| Vérifié | Revue de sécurité à chaque version majeure | Dépôt de l'auteur |
| Communautaire | Contrôles automatiques seulement | Dépôt de l'auteur, chargé après un choix explicite |
