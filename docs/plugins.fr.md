---
description: "Les plugins officiels de Soaig et leurs réglages, comment ils s'appliquent à une requête et comment écrire les vôtres en Lua."
---

# Plugins

Authentification, quotas, métriques : chaque règle de Soaig est un plugin. Vous activez ceux dont vous avez
besoin.

<!-- diagram: request -->

## Plugins disponibles

Ils sont livrés avec la gateway, dans les sources de
[soaig-core](https://github.com/soaig-org/soaig-core/tree/main/plugins).

### key-auth

Identifie le consumer depuis une clé d'API.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `header_names` | `[X-API-Key]` | En-têtes qui peuvent porter la clé, dans l'ordre |
| `query_names` | `[]` | Paramètres d'URL qui peuvent porter la clé. Désactivé par défaut, car les URL finissent dans les journaux |
| `hide_credentials` | `true` | Retire la clé avant d'appeler votre API |

`soaigctl key` génère une clé et son hash. Seul le hash va dans la configuration.

### acl

Autorise ou refuse les consumers selon leurs groupes. Au moins un réglage est obligatoire.

| Réglage | Sens |
| --- | --- |
| `allow` | Seuls les consumers d'un de ces groupes passent |
| `deny` | Les consumers d'un de ces groupes sont refusés, même si `allow` les laisse entrer |

### rate-limiting

Limite les requêtes sur des fenêtres glissantes. Chaque gateway compte de son côté.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `limits` | obligatoire | Une à quatre limites, chacune avec une `window` (`second`, `minute`, `hour`, `day`) et une `limit`. Toutes s'appliquent |
| `by` | `consumer` | Ce qui est compté : `consumer`, `ip`, `header` ou `route` |
| `header_name` | | En-tête qui sert à compter, quand `by` vaut `header` |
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

## À venir

| Plugin | Prévu pour |
| --- | --- |
| JWT, restriction d'IP, taille des requêtes, transformations, OpenTelemetry, envoi des journaux | v0.1 |
| OpenID Connect, mTLS, validation des requêtes, cache, bascule de trafic, WAF | v1.0 |
| [MCP et LLM](ai-gateway.md) | Phase 3 |

## Où s'applique un plugin

Un plugin se rattache à tout un workspace, à un service, à une route ou à un consumer. Un consumer peut se
combiner avec un service ou une route. `rate-limiting` est le seul plugin officiel qui accepte un consumer.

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
