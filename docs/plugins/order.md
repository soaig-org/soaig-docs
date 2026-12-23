---
title: "Order of the plugins and levels"
description: "Which Soaig plugin runs first, and which setting wins when a workspace, a service, a route and a consumer set the same plugin."
---

# Order of the plugins

Two questions come back often: which plugin runs first, and which setting wins when several levels have the same plugin. The kind
of the plugin answers the first one, the level answers the second one.

## Which one runs first

The level does not change the order. All the plugins of a request stand in one line, sorted by their kind: a plugin runs at the same
moment whether you bind it to the service, to the route or to the consumer.

| Order | Plugin | Why here |
| --- | --- | --- |
| 1 | `correlation-id`, then `opentelemetry` | Follow every request, even a refused one |
| 2 | `cors` | Answers the browsers, which ask without a key |
| 3 | `ban`, `ip-restriction`, then `geoip` | Refuse an address or a country before any other work |
| 4 | `jwt`, then `key-auth` | Find who calls: the consumer is known from here |
| 5 | `acl` | Checks the rights of the consumer |
| 6 | `request-size-limiting`, then `rate-limiting` | Refuse what is too large, then what comes too often |
| 7 | `waf` | Inspects what is left, because it costs the most |
| 8 | `mcp` | Turns the call of a tool into a request |
| 9 | `request-transformer` | Changes the request |
| 10 | `llm-proxy`, `agent-guard`, `llm-cache`, then `token-budget` | Prepare the call to a model, and check its budget |
| 11 | `response-transformer` | Changes the headers of the response, on the way back |
| 12 | `response-cache` | Gives again an answer already known, once every check has passed |
| 13 | `upstream-auth` | Adds the account of the service, just before the call |
| 14 | `mock` | Answers in place of your API |
| 15 | `fluent-bit`, `http-log`, `prometheus`, then `pricing` | Record the request once it is over |

A plugin that refuses a request stops the line: the next ones do not check it, but those that record still see it. This is also why a
setting for a consumer can only change what comes after the authentication: before it, the gateway does not know who calls.

The number behind this order is the `priority` in the `plugin.yaml` of each plugin: the highest runs first.

## When several levels set the same plugin

Only one setting applies to a request, the most precise one. The limits do not add up. From the first choice to the last:

1. the consumer, on this route
2. the consumer, on this service
3. the consumer, everywhere
4. the route
5. the service
6. the workspace

With `rate-limiting` at three levels:

```yaml
plugins:
  - name: everyone
    plugin: rate-limiting
    service: orders
    config: { limits: [{ window: minute, limit: 100 }] }
  - name: export
    plugin: rate-limiting
    route: export
    config: { limits: [{ window: minute, limit: 10 }] }
  - name: mobile
    plugin: rate-limiting
    consumer: mobile
    config: { limits: [{ window: minute, limit: 1000 }] }
```

| Who calls | A route of `orders` | The route `export` |
| --- | --- | --- |
| `mobile` | 1,000 per minute | 1,000 per minute: its own setting wins over the one of the route |
| Any other consumer | 100 per minute | 10 per minute |

Two different plugins never replace each other: they both run.
