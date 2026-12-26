---
title: "Send logs, metrics and traces to Datadog"
description: "Connect Soaig to Datadog: access logs and security events straight to its API, metrics and traces with the Datadog Agent."
---

# Datadog

The gateways send their logs straight to Datadog, without anything in between. The Datadog Agent brings the metrics and the traces.
Take only what you need.

| What | How |
| --- | --- |
| Access logs | The plugin [`http-log`](plugins/observability.md#http-log) |
| Attacks, refused accesses, sign-ins and changes | [Security events](siem.md) |
| Metrics and traces | The [Datadog Agent](#metrics-and-traces) |

## Prepare Datadog

1. In Datadog, create an API key, and note [your site](https://docs.datadoghq.com/getting_started/site/), such as `datadoghq.eu`.
2. On each gateway, write the key in the file `<workspace>/datadog` of the folder `SOAIG_SECRETS_DIR`.
   Nobody sees it in the configuration.

## Access logs

```yaml
plugins:
  - name: access-log
    plugin: http-log
    config:
      url: https://http-intake.logs.datadoghq.eu/api/v2/logs
      format: datadog
      secret: datadog
```

Put your site in the address. Each request gives a log, with the source and the service `soaig`. Its fields are under `soaig`. This
search finds the errors of a route:

```text
source:soaig @soaig.route:orders @soaig.status:>=500
```

To filter by a field, make it a facet first, in Datadog.

### Send fewer entries

Datadog bills what it receives, and sending every request costs throughput. This option of `http-log` keeps every error, and one
success in ten:

```yaml
sampling_ratio: 0.1
```

What a plugin such as [`waf`](plugins/security.md#waf) found suspicious is always sent. A success then has the field
`sampling_ratio`: it counts for 1 divided by this number.

## Metrics and traces

The Agent reads the metrics of the gateways with this file, `openmetrics.d/conf.yaml`:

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

Datadog then has `soaig.http.requests.count`, for instance. The [other metrics](integrations.md#the-other-metrics) work the same
way, without `_total` at the end of their name. Datadog may charge for custom metrics: list only those that you look at.

For the traces, the Agent opens its OpenTelemetry port with
`DD_OTLP_CONFIG_RECEIVER_PROTOCOLS_HTTP_ENDPOINT=0.0.0.0:4318`. Then turn on both plugins:

```yaml
plugins:
  - name: metrics
    plugin: prometheus
  - name: traces
    plugin: opentelemetry
    config:
      endpoint: http://datadog-agent:4318/v1/traces
```

## When nothing arrives

- The log of the gateway says why logs were lost: `status 403` is a wrong key, or the key of another site.
- `soaig_queue_dropped_total` counts them, by plugin. When the log says `the queue is full`, [send larger
  batches](siem.md#with-a-lot-of-traffic).
- `agent check openmetrics`, on the Agent, shows the metrics that it reads.
- The gateways list in `/status` the secrets that they miss.

!!! note "What was tried"
    The Agent 7.87.0 read these metrics and accepted the traces. The logs were tried with the receiver for Datadog of the
    OpenTelemetry Collector 0.167.0. Nothing was tried yet with a Datadog account.
