---
description: "The official Soaig plugins and their settings, how plugins apply to a request and how to write your own in Lua."
---

# Plugins

Authentication, quotas, metrics: every policy of Soaig is a plugin. You enable the ones you need.

<!-- diagram: request -->

## Available plugins

They come with the gateway, in the sources of
[soaig-core](https://github.com/soaig-org/soaig-core/tree/main/plugins).

### key-auth

Identifies the consumer from an API key.

| Setting | Default | Meaning |
| --- | --- | --- |
| `header_names` | `[X-API-Key]` | Headers that may carry the key, in order |
| `query_names` | `[]` | Query parameters that may carry the key. Off by default, because URLs end up in logs |
| `hide_credentials` | `true` | Removes the key before calling your API |

`soaigctl key` generates a key and its hash. Only the hash goes into the configuration.

### acl

Allows or denies consumers according to their groups. At least one setting is required.

| Setting | Meaning |
| --- | --- |
| `allow` | Only consumers in one of these groups may pass |
| `deny` | Consumers in one of these groups are refused, even if `allow` lets them in |

### rate-limiting

Limits requests over sliding windows. Each gateway counts on its own.

| Setting | Default | Meaning |
| --- | --- | --- |
| `limits` | required | One to four limits, each with a `window` (`second`, `minute`, `hour`, `day`) and a `limit`. They all apply |
| `by` | `consumer` | What is counted: `consumer`, `ip`, `header` or `route` |
| `header_name` | | Header to count by, when `by` is `header` |
| `hide_headers` | `false` | Does not send the RateLimit headers |

Requests without a consumer or without the header are counted per IP address.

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

Lets browsers call an API from another origin.

| Setting | Default | Meaning |
| --- | --- | --- |
| `origins` | required | Allowed origins, such as `https://app.example.com`, or `*` for any |
| `methods` | `GET`, `HEAD`, `PUT`, `PATCH`, `POST`, `DELETE` | Allowed methods |
| `headers` | those the browser asks for | Allowed request headers |
| `exposed_headers` | | Response headers that scripts may read |
| `credentials` | `false` | Allows cookies and authorization. Refused together with the `*` origin |
| `max_age` | `600` | Seconds a browser may cache the preflight answer |

### correlation-id

Adds an identifier to follow a request across services.

| Setting | Default | Meaning |
| --- | --- | --- |
| `header_name` | `X-Request-ID` | Header that carries the identifier |
| `accept_client_id` | `true` | Keeps the identifier of the client when it is well formed |
| `echo` | `true` | Sends the identifier back to the client |

### prometheus

Exposes request metrics to Prometheus, at `/metrics` on the status port of the gateway.

| Setting | Default | Meaning |
| --- | --- | --- |
| `per_consumer` | `false` | Adds a consumer label. Avoid it with thousands of consumers: each one creates new series |

## Coming next

| Plugin | Planned for |
| --- | --- |
| JWT, IP restriction, request size, transformations, OpenTelemetry, log shipping | v0.1 |
| OpenID Connect, mTLS, request validation, cache, traffic split, WAF | v1.0 |
| [MCP and LLM](ai-gateway.md) | Phase 3 |

## Where a plugin applies

A plugin can be bound to a whole workspace, to a service, to a route or to a consumer. A consumer can be
combined with a service or a route. `rate-limiting` is the only official plugin that accepts a consumer.

## Writing a plugin

A plugin is a folder with three files. Start from
[soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template).

| File | Role |
| --- | --- |
| `handler.lua` | The code, which only uses the `soaig` module |
| `schema.json` | The JSON Schema of its settings, checked by the Admin API and the command line |
| `plugin.yaml` | Name, version, phases, priority, where it can be bound, supported Soaig versions |

Put it in `/etc/soaig/plugins/<name>` and allow it on the gateway with `SOAIG_PLUGINS=bundled,<name>`.

!!! warning "A plugin is trusted code"
    Plugins run in the process of the gateway. Only load plugins you have reviewed or whose author you
    trust.
