---
description: "Ce que fait Soaig : gestion d'API, sécurité, observabilité, portail d'admin et AI Gateway, avec la phase d'arrivée de chaque fonction."
---

# Fonctionnalités

La dernière colonne donne la phase d'arrivée de chaque fonction. Rien n'est encore publié, voir la
[feuille de route](roadmap.md).

## Gestion des API

| Fonction | Ce qu'elle fait | Prévu pour |
| --- | --- | --- |
| Services et routes | Routage par hôte, chemin, méthode et en-tête vers vos API | v0.1 |
| Répartition de charge | Plusieurs cibles par service, contrôles de santé, nouvelles tentatives | v0.1 |
| Consumers | Une identité par client de vos API, avec des groupes | v0.1 |
| Configuration à chaud | Une nouvelle configuration s'applique sans redémarrage ni requête perdue | v0.1 |
| Mode autonome | Un conteneur gateway et un fichier, sans control plane ni base de données | v0.1 |
| Workspaces | Un espace par équipe ou par environnement | v1.0 |
| Configuration déclarative | YAML versionné dans Git, diff et simulation avant application, retour arrière | v1.0 |

## Sécurité et trafic

| Fonction | Ce qu'elle fait | Prévu pour |
| --- | --- | --- |
| Jetons d'API | Plusieurs jetons par consumer, avec expiration et rotation sans coupure | v0.1 |
| Rate limiting | Quotas par consumer, groupe, IP ou route, sur plusieurs fenêtres de temps à la fois | v0.1 |
| JWT, ACL, CORS, restriction d'IP | Les contrôles habituels, chacun sous forme de [plugin](plugins.md) | v0.1 |
| OpenID Connect et mTLS | Identité issue de votre fournisseur ou d'un certificat client | v1.0 |
| Validation des requêtes | Seul ce que décrit le document OpenAPI passe | v1.0 |
| WAF | Optionnel, avec l'OWASP Core Rule Set, en détection ou en blocage | v1.0 |

## Observabilité

| Fonction | Ce qu'elle fait | Prévu pour |
| --- | --- | --- |
| Prometheus et OpenTelemetry | Métriques, traces et journaux, envoyés après la réponse | v0.1 |
| Vue de la flotte | État, latence et charge des workers de chaque gateway, en direct | v1.0 |

## Portail d'admin

Une application web servie par le control plane, désactivable par un réglage. Elle n'utilise que
l'Admin API publique : tout ce qu'elle fait peut donc être scripté.

| Fonction | Ce qu'elle fait | Prévu pour |
| --- | --- | --- |
| Gestion | Services, routes, consumers et plugins, avec l'appel d'API et le YAML équivalents | v1.0 |
| Historique | Diff et retour arrière de chaque changement | v1.0 |
| Assistant | Décrivez un changement, relisez le diff, validez. Il n'a jamais plus de droits que vous | Phase 3 |

## AI Gateway

| Fonction | Ce qu'elle fait | Prévu pour |
| --- | --- | --- |
| REST vers MCP | Une API dotée d'un document OpenAPI devient un serveur MCP | Phase 3 |
| Proxy MCP | Authentification, quotas et journaux devant des serveurs MCP existants | Phase 3 |
| LLM Gateway | Un point d'entrée unique vers plusieurs fournisseurs, avec repli et budgets | Phase 3 |

Plus de détails dans [AI Gateway et MCP](ai-gateway.md).
