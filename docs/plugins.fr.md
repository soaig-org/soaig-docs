---
description: "Les plugins officiels de Soaig, comment ils s'appliquent à une requête et comment écrire les vôtres en Lua."
---

# Plugins

Authentification, quotas, transformations, fonctions IA : chaque règle de Soaig est un plugin.

## Plugins officiels

| Plugin | Ce qu'il fait | Prévu pour |
| --- | --- | --- |
| `key-auth` | Jeton d'API par consumer, lu dans un en-tête | v0.1 |
| `rate-limiting` | Quotas par consumer, groupe, IP ou route | v0.1 |
| `jwt` | Vérifie un JWT signé et l'associe à un consumer | v0.1 |
| `acl` | Autorise ou refuse une route selon le groupe du consumer | v0.1 |
| `cors` | En-têtes CORS et requêtes préliminaires | v0.1 |
| `ip-restriction` | Adresses autorisées ou refusées | v0.1 |
| `request-size-limiting` | Refuse les corps trop volumineux | v0.1 |
| `request-transformer`, `response-transformer` | Ajoute, renomme ou retire des en-têtes et des paramètres | v0.1 |
| `correlation-id` | Identifiant de requête transmis à votre API et aux journaux | v0.1 |
| `prometheus`, `opentelemetry`, `http-log` | Métriques, traces et journaux d'accès | v0.1 |
| `openid-connect`, `mtls-auth` | Identité issue d'un fournisseur ou d'un certificat client | v1.0 |
| `request-validation` | Vérifie les requêtes contre le document OpenAPI | v1.0 |
| `proxy-cache`, `traffic-split` | Cache des réponses, bascule progressive | v1.0 |
| `waf` | Pare-feu applicatif avec l'OWASP Core Rule Set | v1.0 |

Les plugins IA sont décrits dans [AI Gateway et MCP](ai-gateway.md).

## Quelle configuration s'applique

Un plugin se rattache à toute la gateway, à un service, à une route ou à un consumer. La configuration
la plus précise l'emporte : route et consumer ensemble, puis route, puis service, puis globale.

## Écrire un plugin

Un plugin est un dossier de trois fichiers :

| Fichier | Rôle |
| --- | --- |
| `handler.lua` | Le code, exécuté aux phases que le plugin déclare |
| `schema.json` | Le JSON Schema de sa configuration, dont le portail tire aussi le formulaire |
| `plugin.yaml` | Nom, version, phases, priorité, permissions, versions de Soaig compatibles |

[soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template) fournira le point de départ,
avec ses tests.

!!! warning "Un plugin est du code de confiance"
    Les plugins s'exécutent dans la gateway, et Lua ne les isole pas les uns des autres. Ne chargez que
    des plugins que vous avez relus ou dont vous connaissez l'auteur.
