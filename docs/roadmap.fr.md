---
description: "La feuille de route de Soaig : socle, gateway v0.1, control plane et portail v1.0, puis AI Gateway."
---

# Feuille de route

Soaig se construit en quatre phases. Elles s'enchaînent dans cet ordre, sans date annoncée.

| Phase | Version | Contenu | État |
| --- | --- | --- | --- |
| 0. Socle | | Dépôts, intégration continue, ce site | En cours |
| 1. Gateway | v0.1 | Routage, plugins essentiels, configuration à chaud, mode autonome, gabarit de plugin | En cours |
| 2. Portail | v1.0 | Portail d'admin, vue de la flotte, workspaces et rôles, WAF, marketplace, chart Helm | Prévu |
| 3. IA | après la v1.0 | REST vers MCP, proxy MCP, LLM Gateway, assistant du portail | Prévu |

## Après la v1.0

- Opérateur Kubernetes, avec la Gateway API.
- Provider Terraform.
- Exécution externe des plugins, pour ceux écrits dans un autre langage que Lua.

## Suivre et influencer

L'avancement est visible dans les [dépôts de soaig-org](https://github.com/soaig-org). Une idée ou
un besoin oublié ? [Ouvrez une issue](https://github.com/soaig-org/soaig-core/issues).
