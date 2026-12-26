---
title: "Send logs, metrics and traces to Splunk"
description: "Connect Soaig to Splunk: access logs and security events with the HTTP Event Collector, metrics and traces with an OpenTelemetry Collector."
---

# Splunk

The gateways send their logs straight to Splunk, without anything in between. An OpenTelemetry Collector brings the metrics and the
traces. Take only what you need.

| What | How |
| --- | --- |
| Access logs | The plugin [`http-log`](plugins/observability.md#http-log) |
| Attacks, refused accesses, sign-ins and changes | [Security events](siem.md) |
| Metrics and traces | An [OpenTelemetry Collector](#metrics-and-traces) |

## Prepare Splunk

1. In Splunk, turn on the **HTTP Event Collector** and create a token. Leave **indexer acknowledgment** off.
2. On each gateway, write the token in the file `<workspace>/splunk` of the folder `SOAIG_SECRETS_DIR`.
   Nobody sees it in the configuration.

The gateway checks the certificate of Splunk. The one that Splunk creates by itself is refused: give it a certificate of an
authority that the gateway knows.

## Access logs

```yaml
plugins:
  - name: access-log
    plugin: http-log
    config:
      url: https://splunk.example.com:8088/services/collector/event
      format: splunk
      secret: splunk
```

Each request gives an entry, with the source `soaig` and the sourcetype `soaig:access`. Its `host` is the domain that the client
asked for. This search counts the errors of each route:

```text
sourcetype="soaig:access" status>=500 | stats count by route
```

### Send fewer entries

Splunk often bills the volume that it receives, and sending every request costs throughput. This option of `http-log` keeps every error, and one
success in ten:

```yaml
sampling_ratio: 0.1
```

What a plugin such as [`waf`](plugins/security.md#waf) found suspicious is always sent. A success then has the field
`sampling_ratio`: it counts for 1 divided by this number. This search estimates the requests of each route:

```text
sourcetype="soaig:access" | eval requests=1/coalesce(sampling_ratio, 1) | stats sum(requests) by route
```


## Metrics and traces

The [collector](https://opentelemetry.io/docs/collector/), in its distribution `contrib`, reads the metrics of the gateways, receives
their traces, and gives both to Splunk:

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

Create both indexes first: `soaig_metrics` is an index of metrics, and `soaig` of events. Splunk accepts what goes to an
index that does not exist, then drops it. Then turn on both plugins:

```yaml
plugins:
  - name: metrics
    plugin: prometheus
  - name: traces
    plugin: opentelemetry
    config:
      endpoint: http://collector:4318/v1/traces
```

This search gives the requests of each route, all gateways together:

```text
| mstats latest(_value) AS requests WHERE index=soaig_metrics metric_name=soaig_http_requests_total BY service.instance.id, route, status
| stats sum(requests) BY route, status
```

## When nothing arrives

- The log of the gateway says why entries were lost: `status 403` is a wrong token, `status 400` often an index that the token
  may not use.
- `lua ssl certificate verify error` means that the gateway does not trust the certificate of Splunk.
- The messages of Splunk name the indexes that do not exist. They also speak of a metric that is "not properly structured" when a
  gateway stops: the collector says so with an empty value, and nothing is lost.
- `soaig_queue_dropped_total` counts them, by plugin. When the log says `the queue is full`, [send larger
  batches](siem.md#with-a-lot-of-traffic).
- The gateways list in `/status` the secrets that they miss.

!!! note "What was tried"
    These settings and searches were tried with Splunk Enterprise 10.9.0 and the OpenTelemetry Collector 0.167.0, on one machine.
    Splunk Cloud was not tried.
