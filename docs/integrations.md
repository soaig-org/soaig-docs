---
title: "Connect Prometheus, Grafana, OpenTelemetry"
description: "Connect Soaig to your tools: Prometheus, Grafana, OpenTelemetry, Fluent Bit, Redis or Valkey, and your identity provider."
---

# Integrations

**Every integration on this page is optional.** Soaig works without any of them, and nothing is sent to a tool that you did not
connect. When you need one, it takes a few lines of configuration, most often a [plugin](plugins.md).

The control plane only asks GitHub, once a day, whether a newer Soaig exists. [One setting](operations.md#update) turns this off.

<!-- diagram: integrations -->

## What Soaig really needs

| To run | You need | You do not need |
| --- | --- | --- |
| A gateway alone | Its container and one configuration file | A database, a control plane, Redis |
| Gateways with a control plane and the portal | The two containers, PostgreSQL, and certificates that `soaigctl` creates | Redis, Kubernetes, a monitoring tool, an identity provider |

Redis or Valkey is only for what several gateways share: quotas, [bans](plugins/security.md#ban) and the
answers of [`llm-cache`](plugins/ai.md#llm-cache). Kubernetes is one way to run Soaig, not a condition.
This is part of what keeps Soaig [small on purpose](architecture.md#small-on-purpose).

## Metrics: Prometheus and Grafana

See the traffic, the errors and the latency of each route. Turn on the [`prometheus`](plugins/observability.md#prometheus) plugin for
the whole gateway:

```yaml
plugins:
  - name: metrics
    plugin: prometheus
```

Then let Prometheus read the status port of each gateway:

```yaml
scrape_configs:
  - job_name: soaig-gateway
    static_configs:
      - targets: [gateway:8100]
```

| Metric | What it measures |
| --- | --- |
| `soaig_http_requests_total` | Requests, by route and status |
| `soaig_http_request_duration_seconds` | Total time to serve a request |
| `soaig_http_upstream_duration_seconds` | Time spent waiting for your API |
| `soaig_http_fallbacks_total` | Failures of a provider that [another one replaced](ai-gateway.md#when-a-provider-fails), by status |

For Grafana, import the [dashboard of soaig-core](https://github.com/soaig-org/soaig-core/blob/main/deploy/observability/soaig.json). It reads the
data source whose identifier is `prometheus`. To see both at work, run `./start.sh --obs` in soaig-core.

### The other metrics

The same address gives these ones when they have something to say. Most of them come from the plugin that you use, without `prometheus`:

| Metric | What it measures |
| --- | --- |
| `soaig_llm_tokens_total` | Tokens, by model and kind, with the plugin `prometheus` |
| `soaig_llm_first_chunk_seconds` | Time before the first part of a stream of a model, with the plugin `prometheus` |
| `soaig_llm_cache_requests_total` | Calls to a model that [`llm-cache`](plugins/ai.md#llm-cache) could answer, by result |
| `soaig_semantic_cache_requests_total`, `soaig_semantic_cache_tokens_total` | Questions that [`semantic-cache`](plugins/ai.md#semantic-cache) could answer, by result, and the tokens of its two models |
| `soaig_mcp_tool_calls_total` | Calls of [MCP tools](plugins/ai.md#mcp), by result |
| `soaig_cache_requests_total` | Requests that [`response-cache`](plugins/traffic.md#response-cache) could answer, by result |
| `soaig_waf_requests_total`, `soaig_waf_duration_seconds` | What the [firewall](plugins/security.md#waf) found, and the time that it took |
| `soaig_bans_total`, `soaig_banned_requests_total` | Addresses [banned](plugins/security.md#ban), and requests refused for this reason |
| `soaig_connections_refused_total` | Requests refused by [`connection-limiting`](plugins/traffic.md#connection-limiting) |
| `soaig_under_attack_refused_total` | Requests refused [during an attack](plugins/security.md#under-attack) |
| `soaig_data_mapper_duration_seconds` | Time spent in a filter of [`data-mapper`](plugins/transformation.md#data-mapper) |
| `soaig_queue_dropped_total` | Log entries and traces lost, by plugin |
| `soaig_target_healthy` | Result of the [health checks](operations.md#health-checks): 1 or 0 |
| `soaig_node_requests_total` | Requests of the gateway, by class of status |
| `soaig_node_snapshot_version` | Version of the configuration that the gateway applies |

The [load of the workers](operations.md#watch-the-load) has its own metrics.

The control plane gives `soaig_certificate_expiry_timestamp_seconds`: when the
[certificate of each host](admin-api.md#give-a-certificate-to-a-workspace) of a workspace expires.

### Know which gateways are late

From version 0.4.0, the control plane counts the gateways that run an older version of Soaig than its own. Create a
[token](admin-api.md#users-and-roles) for Prometheus, and let it read the port of the Admin API:

```yaml
scrape_configs:
  - job_name: soaig-control-plane
    authorization:
      credentials_file: /etc/prometheus/soaig-token
    static_configs:
      - targets: [control-plane:8001]
```

On Kubernetes with the Prometheus operator, the Helm chart declares it with `controlPlane.podMonitor`, once the token is in a secret: see its
[update section](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#update).

`soaig_gateways_to_upgrade` gives the number of gateways, by cluster. This rule leaves you an hour to update them:

```yaml
groups:
  - name: soaig
    rules:
      - alert: SoaigGatewaysToUpgrade
        expr: max by (cluster) (soaig_gateways_to_upgrade) > 0
        for: 1h
```

The metric counts the gateways without cluster, and those of the clusters where the user of the token reads a workspace.
The role `viewer` in one workspace of each cluster is enough, with a token that
[only watches](monitoring.md#create-a-token-that-only-watches). The control plane can also
[look for problems](monitoring.md) and count them in `soaig_problems`.

## Traces: OpenTelemetry

Find where a slow request spends its time. The [`opentelemetry`](plugins/observability.md#opentelemetry) plugin sends the traces to any
collector that receives OTLP over HTTP. Here, one request in ten:

```yaml
plugins:
  - name: traces
    plugin: opentelemetry
    config:
      endpoint: http://collector:4318/v1/traces
      sampling_ratio: 0.1
```

A trace started by the client goes on through the gateway, to your API.

## Logs: any HTTP receiver

The gateway writes its access log in JSON on the standard output, up to a second after the request. The [`http-log`](plugins/observability.md#http-log) plugin also sends
it to an address of your choice, in batches:

```yaml
plugins:
  - name: access-log
    plugin: http-log
    config:
      url: https://logs.example.com/soaig
      secret: logs
```

`secret` is the name of the file that holds the token, in the folder of the workspace under `SOAIG_SECRETS_DIR`. Two products have
their own guide: [Splunk](splunk.md) and [Datadog](datadog.md).

## Security events: your SIEM

Send the attacks, the refused accesses, the sign-ins and the changes to the product of your security team:
[Security events for a SOC](siem.md).

## Whole exchanges: Fluent Bit

Keep the requests and the responses, then send them wherever Fluent Bit can. You choose what each entry holds. This example
sends the headers, and leaves out the bodies, which may hold personal data:

```yaml
plugins:
  - name: exchanges
    plugin: fluent-bit
    route: orders
    config:
      url: http://fluent-bit:9880/soaig
      include: [request_headers, response_headers]
```

On the side of Fluent Bit, open its HTTP input. The path of the address becomes the tag:

```yaml
pipeline:
  inputs:
    - name: http
      port: 9880
  outputs:
    - name: stdout
      match: soaig
```

## Identity: your provider

Keep the accounts you already have. The [`jwt`](plugins/access.md#jwt) plugin checks the tokens with the public keys of their
issuer, without calling it on each request:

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

The provider must publish its keys as a JSON Web Key Set, as OpenID Connect providers do. Copy both addresses from its
documentation. To sign people in with a browser, use the plugin [`oidc`](plugins/access.md#oidc).
[AI applications](connect-ai-apps.md) do it by themselves with your provider.

## Shared quotas: Redis or Valkey

Count the requests of all the gateways together. Give each gateway the address of the server with `SOAIG_REDIS_URL`, then
set `shared`:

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

More in [Operating Soaig](operations.md#quotas-shared-between-gateways).

## Attackers: AbuseIPDB

Before it bans an address that attacks, the gateway can ask [AbuseIPDB](https://www.abuseipdb.com) what others saw. The option is off
by default: read [what is sent](plugins/security.md#ask-abuseipdb-first) before you turn it on.

```yaml
plugins:
  - name: ban
    plugin: ban
    config:
      abuseipdb: { secret: abuseipdb }
```

## Trademarks

The names on this page belong to their owners. They say what Soaig works with: none of these projects or companies
sponsors or endorses it.
