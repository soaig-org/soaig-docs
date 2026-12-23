---
title: "Traffic plugins: quotas, CORS, size, mock"
description: "Control the traffic of your APIs with Soaig: requests per second or per day, size of the bodies, browsers and fixed answers."
---

# Traffic plugins

They keep your API available: not too many requests, not too large, and from the websites that you choose.

## cors

<!-- plugin: cors -->

A browser does not let a page read an API of another domain, unless this API agrees. This plugin gives the agreement, and
answers the preflight requests in place of your API.

```yaml
plugins:
  - name: website
    plugin: cors
    service: orders
    config:
      origins: ["https://app.example.com"]
      credentials: true
```

<!-- settings: cors -->

The gateway does not refuse the other origins: it leaves the CORS headers out, and the browser blocks the page. To refuse a
client, use [`key-auth`](access.md#key-auth) or [`jwt`](access.md#jwt).

## request-size-limiting

<!-- plugin: request-size-limiting -->

Use it where small bodies are the rule, such as a login or a search.

```yaml
plugins:
  - name: small-orders
    plugin: request-size-limiting
    route: orders
    config:
      max_bytes: 65536
```

<!-- settings: request-size-limiting -->

The [limit of the service](../operations.md#largest-request-body) applies in any case: this plugin can only go below it.

| Answer | Reason |
| --- | --- |
| 413 `request_too_large` | The body is over `max_bytes` |
| 411 `length_required` | The gateway cannot know the size of the body before it reads it |

## rate-limiting

<!-- plugin: rate-limiting -->

It protects your API from a client that asks too much, and gives each one its quota. The windows slide: a client cannot use
two daily quotas around midnight.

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

<!-- settings: rate-limiting -->

- `header_name` is required when `by` is `header`.
- A quota set on a service is common to all of its routes.
- `shared` needs a Redis, see [Operating Soaig](../operations.md#quotas-shared-between-gateways).
- The answers carry `RateLimit-Limit`, `RateLimit-Remaining` and `RateLimit-Reset`, for the limit with the fewest requests left.

| Answer | Reason |
| --- | --- |
| 429 `rate_limited` | A limit is reached. `Retry-After` gives the seconds to wait. The refused request is not counted |

## mock

<!-- plugin: mock -->

Use it to work on an application before its API exists.

```yaml
plugins:
  - name: orders-mock
    plugin: mock
    route: orders
    config:
      body: '{"id": 42, "status": "shipped"}'
      delay: 200
```

<!-- settings: mock -->

It runs last: authentication, quotas and CORS still apply. Each route gives a single answer. The statuses 204, 205 and 304
accept no `body`.
