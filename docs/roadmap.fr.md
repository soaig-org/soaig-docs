---
title: "Feuille de route : de l'API Gateway à l'IA"
description: "La feuille de route de Soaig : socle, gateway v0.1, control plane et portail v1.0, puis AI Gateway."
---

# Feuille de route

Soaig se construit en quatre phases. Elles s'enchaînent dans cet ordre, sans date annoncée.
La page [Fonctionnalités](features.md) dit ce qui marche déjà.

<!-- diagram: roadmap -->

| Phase | Version | Contenu | État |
| --- | --- | --- | --- |
| 0. Socle | | Dépôts, intégration continue, ce site | Fait |
| 1. Gateway | v0.1 | Gateway, control plane, Admin API, plugins essentiels, contrôles de santé, quotas partagés, gabarit de plugin | Fait |
| 2. Portail | v1.0 | Depuis la v0.2 : portail d'admin, vue de la flotte, utilisateurs et rôles. À venir : WAF, marketplace, chart Helm | En cours |
| 3. IA | après la v1.0 | Déjà là : première LLM Gateway, REST vers MCP, première MCP App. À venir : proxy MCP, vos propres MCP Apps, repli entre LLM, assistant du portail | En cours |

## Après la v1.0

- Opérateur Kubernetes, avec la Gateway API.
- Provider Terraform.
- Exécution externe des plugins, pour ceux écrits dans un autre langage que Lua.

## Suivre et influencer

L'avancement est visible dans les [dépôts de soaig-org](https://github.com/soaig-org). Une idée ou
un besoin oublié ? [Ouvrez une issue](https://github.com/soaig-org/soaig-core/issues)
ou parlez-en sur [Discord](https://discord.gg/WNWESv4jex).
