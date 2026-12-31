---
title: "Feuille de route : de l'API Gateway à l'IA"
description: "La feuille de route de Soaig : l'API Gateway, le portail, l'AI Gateway, WAF, marketplace et intégrations sont là. Ensuite : la 1.0."
---

# Feuille de route

Soaig se construit étape par étape, dans cet ordre. Aucune date n'est annoncée : une étape sort quand elle marche.
La page [Fonctionnalités](features.md) dit ce qui marche déjà, et le [changelog](changelog.md) ce que chaque version a apporté.

<!-- diagram: roadmap -->

| Étape | Version | Contenu | État |
| --- | --- | --- | --- |
| 1. Gateway | v0.1 | Gateway, control plane, Admin API, plugins essentiels, contrôles de santé, quotas partagés, gabarit de plugin | Fait |
| 2. Portail | v0.2 | Portail d'admin, vue de la flotte, utilisateurs et rôles, journal d'audit, chart Helm | Fait |
| 3. AI Gateway | v0.3 | [LLM Gateway](ai-gateway.md#llm-gateway), [REST vers MCP](ai-gateway.md#exposer-une-api-en-un-clic), première [MCP App](ai-gateway.md#mcp-apps). Aussi les clusters de gateways et l'authentification unique | Fait |
| 4. WAF | v0.4 | [Les attaques détectées, puis bloquées](plugins/security.md#waf), avant d'atteindre vos API. Aussi les [services gRPC](operations.md#services-grpc) et les [hôtes réservés à un workspace](admin-api.md#reserver-des-hotes-a-un-workspace) | Fait |
| 5. Protection et coûts | v0.5 | Un [WAF plus rapide](performance.md#limpact-du-waf), les [bannissements](plugins/security.md#ban), les [pays](plugins/security.md#geoip), les [caches](plugins/traffic.md#response-cache), [un prix par appel](plugins/traffic.md#pricing) et les [plugins de chaque workspace](admin-api.md#choisir-les-plugins-dun-workspace) | Fait |
| 6. Marketplace | v0.6 | Des plugins [installés depuis le portail](marketplace.md) sur toutes les gateways. Aussi le mode [sous attaque](plugins/security.md#under-attack), la [page de statut](monitoring.md#publier-une-page-de-statut), et des [tests de chaos](https://github.com/soaig-org/soaig-core/tree/main/tests/chaos) avant chaque version | Fait |
| 7. Équipes et budgets | v0.7 | Un [budget pour chaque API](plugins/traffic.md#cost-budget), un [responsable pour chaque workspace](portal.md#choisir-qui-contacter), les [droits d'un utilisateur](portal.md#utilisateurs-et-roles) dans un seul onglet, et un nouveau thème clair pour le portail | Fait |
| 8. Certificats et Kubernetes | v0.8 | Des [certificats pour chaque workspace](admin-api.md#donner-un-certificat-a-un-workspace), demandés à Let's Encrypt et renouvelés par Soaig, et les [objets `Ingress`](kubernetes-ingress.md) de Kubernetes. Aussi l'[inscription de vos équipes](admin-api.md#laisser-chacun-creer-son-compte) et des [règles WAF à plusieurs conditions](plugins/security.md#combiner-plusieurs-conditions) | Fait |
| 9. Intégrations | v0.9 | [OpenID Connect pour vos API](plugins/access.md#oidc), événements de sécurité envoyés à [un SIEM](siem.md), journaux envoyés à [Splunk](splunk.md) et [Datadog](datadog.md). Une [installation plus simple](getting-started.md), un [second facteur](admin-api.md#double-authentification) pour le portail, et [vos propres plugins](marketplace.md#essayer-votre-propre-plugin). Pour l'IA, un [prix des tokens](plugins/traffic.md#token-prices) avec un budget mensuel pour chaque utilisateur, et un [cache sémantique](plugins/ai.md#semantic-cache) pour les agents | Fait |
| 10. Clés et HTTPS | v0.10 | Une [clé de signature](deployment.md#changer-la-cle-de-signature) qui change pendant que les gateways servent, des [redirections](plugins/traffic.md#redirect) vers HTTPS, et des [routes réservées à HTTPS](configuration.md#quelle-route-prend-une-requete) | Fait |
| 11. Confiance | v0.11 | Le [TLS mutuel](operations.md#tls-mutuel-mtls), avec vos clients et avec vos services. Des requêtes [comparées à votre document OpenAPI](plugins/security.md#request-validator), et des [webhooks](plugins/access.md#webhook-signature) à leur signature. Pour l'IA, les [outils de chaque consumer](plugins/ai.md#tool-acl) et les [données sensibles masquées](plugins/ai.md#secret-mask). Sur Kubernetes, une première version de la [Gateway API](kubernetes-ingress.md#gateway-api) | Fait |
| 12. Plus léger | v0.12 | Une image avec les seuls [plugins essentiels](marketplace.md), les autres s'installant au besoin. Des [certificats clients](operations.md#tls-mutuel-mtls) signés et révoqués par Soaig, et [deux workspaces comparés](portal.md#comparer-deux-workspaces) | Fait |
| 13. Version 1.0 | v1.0 | Soaig prêt pour la production. Partage du trafic, et la marketplace ouverte aux plugins de la communauté | Prochaine étape |

**Soaig ne sera pas prêt pour la production avant la version 1.0**. D'ici là, les versions servent à l'essayer.

## Aussi prévu

- Des appels à des fonctions hébergées ailleurs, comme AWS Lambda, signés par la gateway. Ensuite, de petites fonctions en WebAssembly.

## La suite de l'AI Gateway

- Proxy MCP, devant les serveurs MCP que vous avez déjà.
- Vos propres interfaces dans les MCP Apps.
- Un assistant dans le portail.

## Après la v1.0

- Opérateur Kubernetes.
- Provider Terraform.
- Exécution externe des plugins, pour ceux écrits dans un autre langage que Lua.

## Suivre et influencer

L'avancement est visible dans les [dépôts de soaig-org](https://github.com/soaig-org). Une idée ou
un besoin oublié ? [Ouvrez une issue](https://github.com/soaig-org/soaig-core/issues)
ou parlez-en sur [Discord](https://discord.gg/WNWESv4jex).
