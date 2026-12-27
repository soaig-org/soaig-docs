---
title: "Envoyer journaux, métriques et traces à Datadog"
description: "Reliez Soaig à Datadog : journaux d'accès et événements de sécurité vers son API, métriques et traces par l'agent Datadog."
---

# Datadog

Les gateways envoient leurs journaux directement à Datadog, sans intermédiaire. L'agent Datadog apporte les métriques et les traces.
Ne prenez que ce qu'il vous faut.

| Quoi | Comment |
| --- | --- |
| Journaux d'accès | Le plugin [`http-log`](plugins/observability.md#http-log) |
| Attaques, accès refusés, connexions et changements | Les [événements de sécurité](siem.md) |
| Métriques et traces | L'[agent Datadog](#metriques-et-traces) |

## Préparer Datadog

1. Dans Datadog, créez une clé d'API, et notez [votre site](https://docs.datadoghq.com/getting_started/site/), comme `datadoghq.eu`.
2. Sur chaque gateway, écrivez la clé dans le fichier `<workspace>/datadog` du dossier `SOAIG_SECRETS_DIR`.
   Personne ne la voit dans la configuration.

## Journaux d'accès

```yaml
plugins:
  - name: access-log
    plugin: http-log
    config:
      url: https://http-intake.logs.datadoghq.eu/api/v2/logs
      format: datadog
      secret: datadog
```

Mettez votre site dans l'adresse. Chaque requête donne un log, avec la source et le service `soaig`. Ses champs sont sous `soaig`.
Cette recherche trouve les erreurs d'une route :

```text
source:soaig @soaig.route:orders @soaig.status:>=500
```

Pour filtrer sur un champ, faites-en d'abord une facette, dans Datadog.

### Envoyer moins d'entrées

Datadog facture ce qu'il reçoit, et envoyer chaque requête coûte du débit. Cette option de `http-log` garde toutes les erreurs, et
un succès sur dix :

```yaml
sampling_ratio: 0.1
```

Ce qu'un plugin comme [`waf`](plugins/security.md#waf) a trouvé suspect est toujours envoyé. Un succès porte alors le champ
`sampling_ratio` : il compte pour 1 divisé par ce nombre.

## Métriques et traces

L'agent lit les métriques des gateways avec ce fichier, `openmetrics.d/conf.yaml` :

```yaml
instances:
  - openmetrics_endpoint: http://gateway:8100/metrics
    namespace: soaig
    metrics:
      - soaig_http_requests: http.requests
      - soaig_http_request_duration_seconds: http.request.duration
      - soaig_http_upstream_duration_seconds: http.upstream.duration
      - soaig_queue_dropped: queue.dropped
```

Datadog a alors `soaig.http.requests.count`, par exemple. Les [autres métriques](integrations.md#les-autres-metriques) marchent de la
même façon, sans `_total` à la fin de leur nom. Datadog peut facturer les métriques personnalisées : ne listez que celles que vous
regardez.

Pour les traces, l'agent ouvre son port OpenTelemetry avec
`DD_OTLP_CONFIG_RECEIVER_PROTOCOLS_HTTP_ENDPOINT=0.0.0.0:4318`. Activez ensuite les deux plugins :

```yaml
plugins:
  - name: metrics
    plugin: prometheus
  - name: traces
    plugin: opentelemetry
    config:
      endpoint: http://datadog-agent:4318/v1/traces
```

## Quand rien n'arrive

- Le journal de la gateway dit pourquoi des logs sont perdus : `status 403` est une mauvaise clé, ou la clé d'un autre site.
- `soaig_queue_dropped_total` les compte, par plugin. Quand le journal dit `the queue is full`, [envoyez des lots plus
  grands](siem.md#avec-beaucoup-de-trafic).
- `agent check openmetrics`, sur l'agent, montre les métriques qu'il lit.
- Les gateways listent dans `/status` les secrets qui leur manquent.

!!! note "Ce qui a été essayé"
    L'agent 7.87.0 a lu ces métriques et accepté les traces. Les logs ont été essayés avec le récepteur pour Datadog du collecteur
    OpenTelemetry 0.167.0. Rien n'a encore été essayé avec un compte Datadog.
