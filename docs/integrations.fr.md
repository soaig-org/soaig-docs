---
title: "Brancher Prometheus, Grafana, OpenTelemetry"
description: "Reliez Soaig à vos outils : Prometheus, Grafana, OpenTelemetry, Fluent Bit, Redis ou Valkey, et votre fournisseur d'identité."
---

# Intégrations

**Toutes les intégrations de cette page sont optionnelles.** Soaig marche sans aucune d'elles, et rien ne part vers un outil que
vous n'avez pas branché. Quand vous en avez besoin, il suffit de quelques lignes de configuration, le plus souvent un
[plugin](plugins.md).

Le control plane demande seulement à GitHub, une fois par jour, s'il existe un Soaig plus récent.
[Un réglage](operations.md#mettre-a-jour) arrête cette question.

<!-- diagram: integrations -->

## Ce qu'il faut vraiment à Soaig

| Pour faire tourner | Il faut | Il ne faut pas |
| --- | --- | --- |
| Une gateway seule | Son conteneur et un fichier de configuration | De base de données, de control plane, de Redis |
| Des gateways avec un control plane et le portail | Les deux conteneurs, PostgreSQL, et des certificats que `soaigctl` crée | De Redis, de Kubernetes, d'outil de supervision, de fournisseur d'identité |

Redis ou Valkey ne sert qu'à ce que plusieurs gateways partagent : les quotas, les [bannissements](plugins/security.md#ban) et les
réponses de [`llm-cache`](plugins/ai.md#llm-cache). Kubernetes est une façon de lancer Soaig, pas une
condition. C'est une partie de ce qui rend Soaig [léger par choix](architecture.md#leger-par-choix).

## Métriques : Prometheus et Grafana

Voyez le trafic, les erreurs et la latence de chaque route. Activez le plugin [`prometheus`](plugins/observability.md#prometheus) pour
toute la gateway :

```yaml
plugins:
  - name: metrics
    plugin: prometheus
```

Laissez ensuite Prometheus lire le port d'état de chaque gateway :

```yaml
scrape_configs:
  - job_name: soaig-gateway
    static_configs:
      - targets: [gateway:8100]
```

| Métrique | Ce qu'elle mesure |
| --- | --- |
| `soaig_http_requests_total` | Les requêtes, par route et par statut |
| `soaig_http_request_duration_seconds` | Le temps total pour servir une requête |
| `soaig_http_upstream_duration_seconds` | Le temps passé à attendre votre API |
| `soaig_http_fallbacks_total` | Les pannes d'un fournisseur [remplacé par un autre](ai-gateway.md#quand-un-fournisseur-est-en-panne), par statut |

Pour Grafana, importez le [tableau de bord de soaig-core](https://github.com/soaig-org/soaig-core/blob/main/deploy/observability/soaig.json). Il lit la
source de données dont l'identifiant est `prometheus`. Pour voir les deux à l'œuvre, lancez `./start.sh --obs` dans
soaig-core.

### Les autres métriques

La même adresse donne celles-ci quand elles ont quelque chose à dire. La plupart viennent du plugin que vous utilisez, sans `prometheus` :

| Métrique | Ce qu'elle mesure |
| --- | --- |
| `soaig_llm_tokens_total` | Les tokens, par modèle et par type, avec le plugin `prometheus` |
| `soaig_llm_first_chunk_seconds` | Le temps avant le premier morceau d'un flux de modèle, avec le plugin `prometheus` |
| `soaig_llm_cache_requests_total` | Les appels à un modèle auxquels [`llm-cache`](plugins/ai.md#llm-cache) pouvait répondre, par résultat |
| `soaig_semantic_cache_requests_total`, `soaig_semantic_cache_tokens_total` | Les questions auxquelles [`semantic-cache`](plugins/ai.md#semantic-cache) pouvait répondre, par résultat, et les tokens de ses deux modèles |
| `soaig_mcp_tool_calls_total` | Les appels d'[outils MCP](plugins/ai.md#mcp), par résultat |
| `soaig_cache_requests_total` | Les requêtes auxquelles [`response-cache`](plugins/traffic.md#response-cache) pouvait répondre, par résultat |
| `soaig_waf_requests_total`, `soaig_waf_duration_seconds` | Ce que le [pare-feu](plugins/security.md#waf) a trouvé, et le temps qu'il a pris |
| `soaig_bans_total`, `soaig_banned_requests_total` | Les adresses [bannies](plugins/security.md#ban), et les requêtes refusées pour cette raison |
| `soaig_connections_refused_total` | Les requêtes refusées par [`connection-limiting`](plugins/traffic.md#connection-limiting) |
| `soaig_under_attack_refused_total` | Les requêtes refusées [pendant une attaque](plugins/security.md#under-attack) |
| `soaig_data_mapper_duration_seconds` | Le temps passé dans un filtre de [`data-mapper`](plugins/transformation.md#data-mapper) |
| `soaig_queue_dropped_total` | Les lignes de journal et les traces perdues, par plugin |
| `soaig_target_healthy` | Le résultat des [contrôles de santé](operations.md#controles-de-sante) : 1 ou 0 |
| `soaig_node_requests_total` | Les requêtes de la gateway, par classe de statut |
| `soaig_node_snapshot_version` | La version de la configuration que la gateway applique |

La [charge des workers](operations.md#surveiller-la-charge) a ses propres métriques.

Le control plane donne `soaig_certificate_expiry_timestamp_seconds` : la date d'expiration du
[certificat de chaque hôte](admin-api.md#donner-un-certificat-a-un-workspace) d'un workspace.

### Savoir quelles gateways sont en retard

Depuis la version 0.4.0, le control plane compte les gateways dont la version de Soaig est plus ancienne que la sienne.
Créez un [jeton](admin-api.md#utilisateurs-et-roles) pour Prometheus, et laissez-le lire le port de l'Admin API :

```yaml
scrape_configs:
  - job_name: soaig-control-plane
    authorization:
      credentials_file: /etc/prometheus/soaig-token
    static_configs:
      - targets: [control-plane:8001]
```

Sur Kubernetes avec l'opérateur Prometheus, le chart Helm le déclare avec `controlPlane.podMonitor`, une fois le jeton dans un secret : voyez sa
[section de mise à jour](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#update), en anglais.

`soaig_gateways_to_upgrade` donne le nombre de gateways, par cluster. Cette règle vous laisse une heure pour les mettre à
jour :

```yaml
groups:
  - name: soaig
    rules:
      - alert: SoaigGatewaysToUpgrade
        expr: max by (cluster) (soaig_gateways_to_upgrade) > 0
        for: 1h
```

La métrique compte les gateways sans cluster, et celles des clusters dont l'utilisateur du jeton lit un workspace. Le rôle
`viewer` dans un workspace de chaque cluster suffit, avec un jeton
qui [ne fait que surveiller](monitoring.md#creer-un-jeton-qui-ne-fait-que-surveiller). Le control plane peut aussi
[chercher les problèmes](monitoring.md) et les compter dans `soaig_problems`.

## Traces : OpenTelemetry

Trouvez où une requête lente passe son temps. Le plugin [`opentelemetry`](plugins/observability.md#opentelemetry) envoie les traces à
tout collecteur qui reçoit de l'OTLP en HTTP. Ici, une requête sur dix :

```yaml
plugins:
  - name: traces
    plugin: opentelemetry
    config:
      endpoint: http://collector:4318/v1/traces
      sampling_ratio: 0.1
```

Une trace commencée par le client continue à travers la gateway, jusqu'à votre API.

## Journaux : tout récepteur HTTP

La gateway écrit son journal d'accès en JSON sur la sortie standard, jusqu'à une seconde après la requête. Le plugin [`http-log`](plugins/observability.md#http-log) l'envoie
aussi à l'adresse de votre choix, par lots :

```yaml
plugins:
  - name: access-log
    plugin: http-log
    config:
      url: https://logs.example.com/soaig
      secret: logs
```

`secret` est le nom du fichier qui contient le token, dans le dossier du workspace sous `SOAIG_SECRETS_DIR`. Deux produits ont leur
propre guide : [Splunk](splunk.md) et [Datadog](datadog.md).

## Événements de sécurité : votre SIEM

Envoyez les attaques, les accès refusés, les connexions et les changements au produit de votre équipe sécurité :
[Événements de sécurité pour un SOC](siem.md).

## Échanges complets : Fluent Bit

Gardez les requêtes et les réponses, puis envoyez-les partout où Fluent Bit sait écrire. Vous choisissez ce que contient
chaque entrée. Cet exemple envoie les en-têtes, et laisse de côté les corps, qui peuvent contenir des données personnelles :

```yaml
plugins:
  - name: exchanges
    plugin: fluent-bit
    route: orders
    config:
      url: http://fluent-bit:9880/soaig
      include: [request_headers, response_headers]
```

Du côté de Fluent Bit, ouvrez son entrée HTTP. Le chemin de l'adresse devient le tag :

```yaml
pipeline:
  inputs:
    - name: http
      port: 9880
  outputs:
    - name: stdout
      match: soaig
```

## Identité : votre fournisseur

Gardez les comptes que vous avez déjà. Le plugin [`jwt`](plugins/access.md#jwt) vérifie les jetons avec les clés publiques de
leur émetteur, sans l'appeler à chaque requête :

```yaml
plugins:
  - name: company-accounts
    plugin: jwt
    route: orders
    config:
      issuer: https://login.example.com
      jwks_uri: https://login.example.com/.well-known/jwks.json
      audiences: [orders]
```

Le fournisseur doit publier ses clés sous forme de JSON Web Key Set, comme le font les fournisseurs OpenID Connect.
Copiez les deux adresses depuis sa documentation. Pour connecter les personnes depuis un navigateur, prenez le plugin
[`oidc`](plugins/access.md#oidc). Les [applications IA](connect-ai-apps.md) le font elles-mêmes avec votre fournisseur.

## Quotas partagés : Redis ou Valkey

Comptez ensemble les requêtes de toutes les gateways. Donnez à chacune l'adresse du serveur avec `SOAIG_REDIS_URL`, puis
réglez `shared` :

```yaml
plugins:
  - name: orders-quota
    plugin: rate-limiting
    route: orders
    config:
      shared: true
      limits:
        - { window: minute, limit: 100 }
```

Plus de détails dans [Exploiter Soaig](operations.md#quotas-partages-entre-gateways).

## Attaquants : AbuseIPDB

Avant de bannir une adresse qui attaque, la gateway peut demander à [AbuseIPDB](https://www.abuseipdb.com) ce que d'autres ont vu.
L'option est éteinte par défaut : lisez [ce qui est envoyé](plugins/security.md#interroger-abuseipdb-dabord) avant de l'activer.

```yaml
plugins:
  - name: ban
    plugin: ban
    config:
      abuseipdb: { secret: abuseipdb }
```

## Marques

Les noms cités sur cette page appartiennent à leurs propriétaires. Ils disent avec quoi Soaig fonctionne : aucun de ces
projets ou entreprises ne le parraine ni ne le recommande.
