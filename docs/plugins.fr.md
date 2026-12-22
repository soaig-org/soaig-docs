---
title: "Plugins : JWT, quotas, CORS, OpenTelemetry"
description: "Les plugins officiels de Soaig et leurs réglages, comment ils s'appliquent à une requête et comment écrire les vôtres en Lua."
---

# Plugins

Authentification, quotas, métriques : chaque règle de Soaig est un plugin. Vous activez ceux dont vous avez
besoin.

<!-- diagram: request -->

Treize sont livrés avec la version 0.1.0, et deux de plus avec la prochaine. Pour les relier à Prometheus, à Grafana ou à
votre fournisseur d'identité, voyez les [intégrations](integrations.md).

<!-- diagram: plugins -->

## Accès

### key-auth

Identifie le consumer depuis une clé d'API.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `header_names` | `[X-API-Key]` | En-têtes qui peuvent porter la clé, dans l'ordre |
| `query_names` | `[]` | Paramètres d'URL qui peuvent porter la clé. Désactivé par défaut, car les URL finissent dans les journaux |
| `hide_credentials` | `true` | Retire la clé avant d'appeler votre API |

`soaigctl key` génère une clé et son hash. Seul le hash va dans la configuration.

### jwt

Identifie le consumer depuis un jeton signé (JWT), vérifié avec les clés publiques de son émetteur.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `issuer` | obligatoire | Émetteur attendu, le champ `iss` |
| `jwks_uri` ou `public_key` | obligatoire | Adresse des clés publiques de l'émetteur, ou une clé au format PEM |
| `algorithms` | `RS256`, `ES256` | Signatures acceptées, aussi `RS384`, `RS512`, `PS256`, `ES384` et `EdDSA` |
| `audiences` |  | Audiences acceptées, le champ `aud`. À remplir quand l'émetteur sert plusieurs API |
| `consumer_claim` | `sub` | Champ comparé au `custom_id` des consumers |
| `consumer_required` | `true` | Refuse les jetons valides qui ne correspondent à aucun consumer |
| `leeway` | `10` | Secondes de décalage d'horloge acceptées |
| `hide_credentials` | `false` | Retire le jeton avant d'appeler votre API |

Les jetons signés avec un secret partagé ne sont pas pris en charge.

### acl

Autorise ou refuse les consumers selon leurs groupes. Au moins un réglage est obligatoire.

| Réglage | Sens |
| --- | --- |
| `allow` | Seuls les consumers d'un de ces groupes passent |
| `deny` | Les consumers d'un de ces groupes sont refusés, même si `allow` les laisse entrer |

### ip-restriction

Autorise ou refuse des adresses, comme `192.0.2.7` ou `10.0.0.0/8`. Au moins un réglage est obligatoire.

| Réglage | Sens |
| --- | --- |
| `allow` | Seules ces adresses passent |
| `deny` | Ces adresses sont refusées, même si `allow` les laisse entrer |

Derrière un répartiteur de charge, réglez d'abord `SOAIG_TRUSTED_PROXIES`, voir
[Exploiter Soaig](operations.md#derriere-un-repartiteur-de-charge).

## Trafic

### rate-limiting

Limite les requêtes sur des fenêtres glissantes.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `limits` | obligatoire | Une à quatre limites, chacune avec une `window` (`second`, `minute`, `hour`, `day`) et une `limit`. Toutes s'appliquent |
| `by` | `consumer` | Ce qui est compté : `consumer`, `ip`, `header` ou `route` |
| `header_name` | | En-tête qui sert à compter, quand `by` vaut `header` |
| `shared` | `false` | Compte ensemble les requêtes de toutes les gateways, voir [Exploiter Soaig](operations.md#quotas-partages-entre-gateways) |
| `hide_headers` | `false` | N'envoie pas les en-têtes RateLimit |

Les requêtes sans consumer ou sans l'en-tête sont comptées par adresse IP.

```yaml
plugins:
  - name: orders-quota
    plugin: rate-limiting
    route: orders
    config:
      limits:
        - { window: second, limit: 20 }
        - { window: day, limit: 10000 }
```

### request-size-limiting

Refuse les requêtes dont le corps est trop gros.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `max_bytes` | obligatoire | Taille maximale du corps, en octets |

`SOAIG_MAX_BODY_SIZE`, 10 Mo par défaut, est la limite de toute la gateway : ce plugin ne peut que descendre
en dessous.

### cors

Permet aux navigateurs d'appeler une API depuis une autre origine.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `origins` | obligatoire | Origines autorisées, comme `https://app.example.com`, ou `*` pour toutes |
| `methods` | `GET`, `HEAD`, `PUT`, `PATCH`, `POST`, `DELETE` | Méthodes autorisées |
| `headers` | ceux que demande le navigateur | En-têtes de requête autorisés |
| `exposed_headers` | | En-têtes de réponse que les scripts peuvent lire |
| `credentials` | `false` | Autorise les cookies et l'autorisation. Refusé avec l'origine `*` |
| `max_age` | `600` | Secondes pendant lesquelles un navigateur garde la réponse préliminaire |

## Transformation

### request-transformer

Change les en-têtes et les paramètres d'URL d'une requête avant qu'elle n'atteigne votre API.

| Réglage | Sens |
| --- | --- |
| `headers.remove` | En-têtes à retirer |
| `headers.set` | En-têtes à ajouter ou à remplacer |
| `query.remove` | Paramètres à retirer |
| `query.set` | Paramètres à ajouter ou à remplacer |

```yaml
plugins:
  - name: orders-version
    plugin: request-transformer
    route: orders
    config:
      headers:
        set: { X-Api-Version: "2" }
      query:
        remove: [debug]
```

Les en-têtes que la gateway écrit elle-même, comme `Host` ou `X-Forwarded-For`, sont refusés.

### response-transformer

Change les en-têtes d'une réponse avant qu'elle n'atteigne le client.

| Réglage | Sens |
| --- | --- |
| `headers.remove` | En-têtes à retirer |
| `headers.set` | En-têtes à ajouter ou à remplacer |

### mock

!!! note "À venir avec la prochaine version"
    Ce plugin est écrit, mais il n'est pas dans les images 0.1.0.

Renvoie une réponse fixe, sans appeler votre API. Il permet de travailler sur une application avant que l'API existe.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `status` | `200` | Statut de la réponse, de 200 à 599 |
| `headers` |  | En-têtes de la réponse. Un corps est envoyé en `application/json`, sauf si vous réglez `Content-Type` |
| `body` |  | Texte de la réponse |
| `delay` | `0` | Millisecondes à attendre avant de répondre, 60000 au plus, pour imiter une API lente |

```yaml
plugins:
  - name: orders-mock
    plugin: mock
    route: orders
    config:
      body: '{"id": 42, "status": "shipped"}'
      delay: 200
```

Il passe en dernier : l'authentification, les quotas et CORS s'appliquent toujours. Chaque route donne une seule réponse.

## Observabilité

### correlation-id

Ajoute un identifiant pour suivre une requête d'un service à l'autre.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `header_name` | `X-Request-ID` | En-tête qui porte l'identifiant |
| `accept_client_id` | `true` | Garde l'identifiant du client quand il est bien formé |
| `echo` | `true` | Renvoie l'identifiant au client |

### prometheus

Expose les métriques des requêtes à Prometheus, sur `/metrics` au port d'état de la gateway.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `per_consumer` | `false` | Ajoute une étiquette par consumer. À éviter avec des milliers de consumers : chacun crée de nouvelles séries |

### opentelemetry

Envoie une trace des requêtes à un collecteur OpenTelemetry, en OTLP/HTTP.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `endpoint` | obligatoire | Adresse pour les traces, comme `http://collector:4318/v1/traces` |
| `headers` |  | En-têtes à envoyer, comme `Authorization` |
| `service_name` | `soaig` | Nom de la gateway dans les traces |
| `sampling_ratio` | `1` | Part des traces à enregistrer, de 0 à 1. Une trace commencée par le client garde sa propre décision |
| `batch_size`, `flush_interval` | `200`, `1` | Taille maximale d'un lot, et secondes d'attente avant son envoi |

### http-log

Envoie le journal d'accès à une adresse HTTP, par lots, sous forme de tableau JSON.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `url` | obligatoire | Adresse qui reçoit les entrées |
| `headers` |  | En-têtes à envoyer, comme `Authorization` |
| `batch_size`, `flush_interval` | `200`, `1` | Taille maximale d'un lot, et secondes d'attente avant son envoi |

### fluent-bit

!!! note "À venir avec la prochaine version"
    Ce plugin est écrit, mais il n'est pas dans les images 0.1.0.

Envoie chaque requête et sa réponse, en-têtes et corps compris, à l'entrée HTTP de Fluent Bit.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `url` | obligatoire | Adresse de l'entrée HTTP. Son chemin devient le tag |
| `headers` |  | En-têtes à envoyer, comme `Authorization` |
| `max_body_bytes` | `65536` | Plus longue partie de chaque corps à envoyer, 262144 au plus. `0` n'envoie aucun corps |
| `hide` |  | En-têtes et paramètres à masquer, en plus des plus courants |
| `batch_size`, `flush_interval` | `200`, `1` | Taille maximale d'un lot, et secondes d'attente avant son envoi |

!!! warning "Les corps partent tels quels"
    Les secrets courants des en-têtes et des paramètres sont masqués, comme `Authorization`, `Cookie` ou `X-API-Key`.
    Les corps ne sont pas modifiés : ils peuvent contenir des mots de passe et des données personnelles. Réglez
    `max_body_bytes: 0` là où cela compte.

## À venir

| Plugin | Prévu pour |
| --- | --- |
| OpenID Connect, mTLS, validation des requêtes, cache, bascule de trafic, WAF | v1.0 |
| [MCP et LLM](ai-gateway.md) | Phase 3 |

## Où s'applique un plugin

Un plugin se rattache à tout un workspace, à un service, à une route ou à un consumer. Un consumer peut se
combiner avec un service ou une route. Parmi les plugins officiels,
`rate-limiting`, `request-size-limiting` et les deux transformers acceptent un consumer.

## Écrire un plugin

Un plugin est un dossier de trois fichiers. Partez de
[soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template).

| Fichier | Rôle |
| --- | --- |
| `handler.lua` | Le code, qui n'utilise que le module `soaig` |
| `schema.json` | Le JSON Schema de ses réglages, vérifié par l'Admin API et la ligne de commande |
| `plugin.yaml` | Nom, version, phases, priorité, rattachements possibles, versions de Soaig compatibles |

Placez-le dans `/etc/soaig/plugins/<nom>` et autorisez-le sur la gateway avec
`SOAIG_PLUGINS=bundled,<nom>`.

!!! warning "Un plugin est du code de confiance"
    Les plugins s'exécutent dans le processus de la gateway. Ne chargez que des plugins que vous avez relus
    ou dont vous connaissez l'auteur.
