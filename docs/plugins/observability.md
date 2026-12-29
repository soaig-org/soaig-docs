---
title: "Observability plugins: metrics, traces, logs"
description: "See what passes through Soaig: identifiers, OpenTelemetry traces, Prometheus metrics, access logs and whole exchanges."
---

# Observability plugins

They tell what happened to each request, and never refuse one. Each is optional: [Integrations](../integrations.md) shows how
to connect them to your tools.

## correlation-id

<!-- plugin: correlation-id -->

When a request crosses several services, the same identifier in all their logs lets you follow it. Your API receives it in the
header, and the client gets it back.

```yaml
plugins:
  - name: request-id
    plugin: correlation-id
```

<!-- settings: correlation-id -->

An identifier of a client is well formed with 128 characters at most, among letters, digits and `-`, `_`, `.`, `:`. Any other
one is replaced.

## opentelemetry

<!-- plugin: opentelemetry -->

Each request gives a span, with its route, its consumer, its status and the time spent in your API. Your API receives the
`traceparent` header, so its own spans join the same trace.

```yaml
plugins:
  - name: traces
    plugin: opentelemetry
    config:
      endpoint: http://collector:4318/v1/traces
      sampling_ratio: 0.1
```

<!-- settings: opentelemetry -->

For a call to a model, the span also holds the model and its tokens, never the messages.

## fluent-bit

<!-- plugin: fluent-bit -->

Use it to keep whole exchanges, for an audit or to understand an error. For the access log alone, `http-log` is enough.

```yaml
plugins:
  - name: exchanges
    plugin: fluent-bit
    route: orders
    config:
      url: http://fluent-bit:9880/soaig
```

<!-- settings: fluent-bit -->

!!! warning "Bodies are sent as they are"
    The usual secrets in the headers and the parameters are hidden, such as `Authorization`, `Cookie` or `X-API-Key`.
    So are the ones where `key-auth` finds a key and where `upstream-auth` puts a secret, whatever their name.
    The bodies are not changed: they may hold passwords and personal data. Leave `request_body` and
    `response_body` out of `include` where it matters.

The entries leave after the response. When Fluent Bit is slow or down, each worker of the gateway keeps up to 10,000 entries or 32 MB, for
five minutes, and sends them when it is back. The others are dropped and counted in `soaig_queue_dropped_total`: your traffic never
waits.

### Keep the entries when Fluent Bit crashes

Once Fluent Bit has received an entry, it must not lose it. By default, it keeps the entries in memory. A normal stop loses
nothing, but a crash can: in our test, a `kill` lost 61 entries out of 7,200. Turn on its storage on disk, and give this
folder a volume:

```yaml
service:
  storage.path: /var/lib/fluent-bit
pipeline:
  inputs:
    - name: http
      port: 9880
      storage.type: filesystem
```

With this storage, two `kill` lost none of 3,600 entries. Leave its option `storage.checksum` off, as it is by default: with it, the same
kind of test lost 81 entries out of 3,600.

## http-log

<!-- plugin: http-log -->

An entry holds the date, the client, the method, the path, the status, the sizes, the times, the route and the consumer. It
holds neither headers nor URL parameters, where secrets may be.

```yaml
plugins:
  - name: access-log
    plugin: http-log
    config:
      url: https://logs.example.com/soaig
```

<!-- settings: http-log -->

## prometheus

<!-- plugin: prometheus -->

Prometheus reads the metrics at `/metrics`, on the status port of the gateway.

```yaml
plugins:
  - name: metrics
    plugin: prometheus
```

<!-- settings: prometheus -->

| Metric | What it measures |
| --- | --- |
| `soaig_http_requests_total` | Requests, by route and status |
| `soaig_http_request_duration_seconds` | Total time to serve a request |
| `soaig_http_upstream_duration_seconds` | Time spent waiting for your API |
| `soaig_http_fallbacks_total` | Failures of a provider that [another one replaced](../ai-gateway.md#when-a-provider-fails), by status |
| `soaig_llm_tokens_total` | Tokens, by route, model and type |
| `soaig_llm_first_chunk_seconds` | Time before the first part of the stream of a model |
