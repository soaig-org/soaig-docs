---
title: "Envoyer journaux, métriques et traces à Splunk"
description: "Reliez Soaig à Splunk : journaux d'accès et événements de sécurité par le HTTP Event Collector, métriques et traces par OpenTelemetry."
---

# Splunk

Les gateways envoient leurs journaux directement à Splunk, sans intermédiaire. Un collecteur OpenTelemetry apporte les métriques et
les traces. Ne prenez que ce qu'il vous faut.

| Quoi | Comment |
| --- | --- |
| Journaux d'accès | Le plugin [`http-log`](plugins/observability.md#http-log) |
| Attaques, accès refusés, connexions et changements | Les [événements de sécurité](siem.md) |
| Métriques et traces | Un [collecteur OpenTelemetry](#metriques-et-traces) |

## Préparer Splunk

1. Dans Splunk, activez le **HTTP Event Collector** et créez un token. Laissez l'**accusé de réception de l'indexeur** désactivé.
2. Sur chaque gateway, écrivez le token dans le fichier `<workspace>/splunk` du dossier `SOAIG_SECRETS_DIR`.
   Personne ne le voit dans la configuration.

La gateway vérifie le certificat de Splunk. Celui que Splunk crée tout seul est refusé : donnez-lui le certificat d'une autorité que
la gateway connaît.

## Journaux d'accès

```yaml
plugins:
  - name: access-log
    plugin: http-log
    config:
      url: https://splunk.example.com:8088/services/collector/event
      format: splunk
      secret: splunk
```

Chaque requête donne une entrée, avec la source `soaig` et le sourcetype `soaig:access`. Cette recherche compte les erreurs de
chaque route :

```text
sourcetype="soaig:access" status>=500 | stats count by route
```

## Métriques et traces

Le [collecteur](https://opentelemetry.io/docs/collector/), dans sa distribution `contrib`, lit les métriques des gateways, reçoit
leurs traces, et donne les deux à Splunk :

```yaml
receivers:
  prometheus:
    config:
      scrape_configs:
        - job_name: soaig
          static_configs:
            - targets: [gateway:8100]
  otlp:
    protocols:
      http:
        endpoint: 0.0.0.0:4318
exporters:
  splunk_hec/metrics:
    endpoint: https://splunk.example.com:8088/services/collector
    token: ${env:SPLUNK_TOKEN}
    source: soaig
    index: soaig_metrics
  splunk_hec/traces:
    endpoint: https://splunk.example.com:8088/services/collector
    token: ${env:SPLUNK_TOKEN}
    source: soaig
    sourcetype: soaig:trace
    index: soaig
service:
  pipelines:
    metrics: { receivers: [prometheus], exporters: [splunk_hec/metrics] }
    traces: { receivers: [otlp], exporters: [splunk_hec/traces] }
```

Créez d'abord les deux index : `soaig_metrics` est un index de métriques, et `soaig` d'événements. Activez ensuite les deux
plugins :

```yaml
plugins:
  - name: metrics
    plugin: prometheus
  - name: traces
    plugin: opentelemetry
    config:
      endpoint: http://collector:4318/v1/traces
```

## Quand rien n'arrive

- Le journal de la gateway dit pourquoi des entrées sont perdues : `status 403` est un mauvais token, `status 400` souvent un index
  que le token ne peut pas utiliser.
- `soaig_queue_dropped_total` les compte, par plugin.
- Les gateways listent dans `/status` les secrets qui leur manquent.

!!! note "Ce qui a été essayé"
    Ces réglages ont été essayés avec le récepteur pour Splunk du collecteur OpenTelemetry 0.167.0, pas encore avec Splunk
    lui-même.
