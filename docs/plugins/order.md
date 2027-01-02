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
| 3 | `ban`, `connection-limiting`, `ip-restriction`, then `geoip` | Refuse an address or a country before any other work |
| 4 | `scheduler`, `csp`, then `redirect` | Close the API at its hours, receive the reports of the browsers, or send the client elsewhere, before looking at its key |
| 5 | `jwt`, `oidc`, `key-auth`, then `webhook-signature` | Find who calls: the consumer is known from here |
| 6 | `acl`, then `under-attack` | Check the rights of the consumer, then limit the clients that are not known |
| 7 | `request-size-limiting`, then `rate-limiting` | Refuse what is too large, then what comes too often |
| 8 | `waf` | Inspects what is left, because it costs the most |
| 9 | `tool-acl`, `mcp`, then `request-validator` | Check the rights on the tool, turn its call into a request, then compare the request with the OpenAPI document |
| 10 | `request-transformer` | Changes the request |
| 11 | `secret-mask`, `llm-proxy`, `agent-guard`, `llm-cache`, `semantic-cache`, then `token-budget` | Mask what a model must not read, prepare the call to a model, and check its budget |
| 12 | `response-transformer` | Changes the headers of the response, on the way back |
| 13 | `response-cache` | Gives again an answer already known, once every check has passed |
| 14 | `data-mapper` | Changes the JSON, of the request and of the answer |
| 15 | `upstream-auth` | Adds the account of the service, just before the call |
| 16 | `mock` | Answers in place of your API |
| 17 | `fluent-bit`, `http-log`, `siem`, `prometheus`, then `pricing` | Record the request once it is over |
| 18 | `compression` | Compresses the answer that all the others have read or changed |

A plugin that refuses a request stops the line: the next ones do not check it, but those that record still see it. This is also why a
setting for a consumer can only change what comes after the authentication: before it, the gateway does not know who calls.

## Change the order

This order suits most APIs. From version 0.5.0, you can give a plugin another place, with a `priority` from 1 to 10000: the
highest runs first. `GET /v1/plugins` gives the usual number of each one, such as 998 for `key-auth` and 900 for
`rate-limiting`. In the portal, drag the plugin in the tab **Plugins** of a route, a service or a workspace. The empty field **Priority** of its form shows this number.

This quota comes before the authentication. It also slows down those who try keys at random:

```yaml
plugins:
  - name: attempts
    plugin: rate-limiting
    route: orders
    priority: 1100
    config: { by: ip, limits: [{ window: minute, limit: 60 }] }
```

!!! warning "What comes before the authentication does not know the consumer"
    A quota by consumer then counts by address, and the settings of a consumer do not apply. The portal warns you. For the same
    reason, a plugin set on a consumer has no `priority`.

The `priority` belongs to the setting that applies: when a route sets the plugin again without one, it is back in its usual place.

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
