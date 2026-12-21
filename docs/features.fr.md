---
description: "Ce que Soaig fait aujourd'hui et ce qui vient ensuite : gestion d'API, sécurité, observabilité, portail d'admin et AI Gateway."
---

# Fonctionnalités

**Disponible** veut dire que la fonction marche dans les sources de
[soaig-core](https://github.com/soaig-org/soaig-core). Aucune version n'est encore publiée. Pour les autres,
la dernière colonne donne l'étape prévue, voir la [feuille de route](roadmap.md).

## Gestion des API

| Fonction | Ce qu'elle fait | État |
| --- | --- | --- |
| Services et routes | Routage par hôte, joker, préfixe de chemin, méthode et en-tête | Disponible |
| Répartition de charge | Poids, nouvelles tentatives, réutilisation des connexions, flux et WebSocket | Disponible |
| Configuration à chaud | Une nouvelle configuration s'applique en quelques secondes, sans requête perdue | Disponible |
| Fichiers déclaratifs | YAML gardé dans Git, avec simulation | Disponible |
| Workspaces | Un espace par équipe ou par environnement | Disponible |
| Mode autonome | Une gateway et un fichier, sans control plane ni base de données | Disponible |
| Contrôles de santé | Les cibles en panne sont mises de côté | Prévu |
| Portail d'admin | Interface web au-dessus de l'Admin API | v1.0 |

## Sécurité et trafic

| Fonction | Ce qu'elle fait | État |
| --- | --- | --- |
| Clés d'API | Plusieurs clés par consumer, avec une date d'expiration. Seul leur hash est gardé | Disponible |
| Groupes | Routes autorisées ou refusées selon le groupe du consumer | Disponible |
| Rate limiting | Quotas par consumer, adresse, en-tête ou route, sur chaque gateway | Disponible |
| CORS | Appels depuis un navigateur sur une autre origine | Disponible |
| Quotas partagés entre gateways | Un seul compteur pour toute la flotte | Prévu |
| JWT, restriction d'IP, transformations | D'autres [plugins](plugins.md) | v0.1 |
| Utilisateurs, rôles et journal d'audit | Qui peut changer quoi, et qui l'a fait | v1.0 |
| OpenID Connect, validation des requêtes, WAF | D'autres [plugins](plugins.md) | v1.0 |

## Observabilité

| Fonction | Ce qu'elle fait | État |
| --- | --- | --- |
| Prometheus | Métriques par route et par service, avec un tableau Grafana en développement | Disponible |
| Journal d'accès | JSON sur la sortie standard | Disponible |
| État des gateways | Lu par l'[Admin API](admin-api.md) | Disponible |
| OpenTelemetry | Traces et journaux | v0.1 |

## AI Gateway

| Fonction | Ce qu'elle fait | État |
| --- | --- | --- |
| REST vers MCP | Une API dotée d'un document OpenAPI devient un serveur MCP | Phase 3 |
| Proxy MCP | Authentification, quotas et journaux devant des serveurs MCP existants | Phase 3 |
| LLM Gateway | Un point d'entrée unique vers plusieurs fournisseurs, avec repli et budgets | Phase 3 |

Plus de détails dans [AI Gateway et MCP](ai-gateway.md).
