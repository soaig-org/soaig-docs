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

Chaque requête donne une entrée, avec la source `soaig` et le sourcetype `soaig:access`. Son `host` est le domaine demandé par le
client. Cette recherche compte les erreurs de chaque route :

```text
sourcetype="soaig:access" status>=500 | stats count by route
```

### Envoyer moins d'entrées

Splunk facture souvent le volume qu'il reçoit, et envoyer chaque requête coûte du débit. Cette option de `http-log` garde toutes les erreurs, et
un succès sur dix :

```yaml
sampling_ratio: 0.1
```

Ce qu'un plugin comme [`waf`](plugins/security.md#waf) a trouvé suspect est toujours envoyé. Un succès porte alors le champ
`sampling_ratio` : il compte pour 1 divisé par ce nombre. Cette recherche estime les requêtes de chaque route :

```text
sourcetype="soaig:access" | eval requests=1/coalesce(sampling_ratio, 1) | stats sum(requests) by route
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

Créez d'abord les deux index : `soaig_metrics` est un index de métriques, et `soaig` d'événements. Splunk accepte ce qui va
vers un index qui n'existe pas, puis le jette. Activez ensuite les deux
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

Cette recherche donne les requêtes de chaque route, toutes gateways confondues :

```text
| mstats latest(_value) AS requests WHERE index=soaig_metrics metric_name=soaig_http_requests_total BY service.instance.id, route, status
| stats sum(requests) BY route, status
```

## Quand rien n'arrive

- Le journal de la gateway dit pourquoi des entrées sont perdues : `status 403` est un mauvais token, `status 400` souvent un index
  que le token ne peut pas utiliser.
- `lua ssl certificate verify error` veut dire que la gateway ne connaît pas l'autorité du certificat de Splunk.
- Les messages de Splunk nomment les index qui n'existent pas. Ils parlent aussi d'une métrique « not properly structured » quand une
  gateway s'arrête : le collecteur le signale par une valeur vide, et rien n'est perdu.
- `soaig_queue_dropped_total` les compte, par plugin. Quand le journal dit `the queue is full`, [envoyez des lots plus
  grands](siem.md#avec-beaucoup-de-trafic).
- Les gateways listent dans `/status` les secrets qui leur manquent.

!!! note "Ce qui a été essayé"
    Ces réglages et ces recherches ont été essayés avec Splunk Enterprise 10.9.0 et le collecteur OpenTelemetry 0.167.0, sur une
    seule machine. Splunk Cloud n'a pas été essayé.
