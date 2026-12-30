---
title: "Traffic plugins: quotas, cache, CORS, costs"
description: "Control the traffic of your APIs with Soaig: requests per second or per day, a cache of the answers, browsers, size of the bodies and price of the calls."
---

# Traffic plugins

They keep your API available: not too many requests, not too large, and from the websites that you choose.
Two more save its work and count its cost: `response-cache` and `pricing`. `redirect` sends the clients elsewhere, such as to HTTPS.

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

The plugin alone decides which origins are allowed: it replaces the CORS headers that your API may send. The gateway does not refuse the other origins: it leaves the CORS headers out, and the browser blocks the page. To refuse a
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
- A client without consumer is counted by its address, and an IPv6 address with its whole /64.
- `shared` needs a Redis, see [Operating Soaig](../operations.md#quotas-shared-between-gateways).
- The answers carry `RateLimit-Limit`, `RateLimit-Remaining` and `RateLimit-Reset`, for the limit with the fewest requests left.

| Answer | Reason |
| --- | --- |
| 429 `rate_limited` | A limit is reached. `Retry-After` gives the seconds to wait. The refused request is not counted |

## connection-limiting

<!-- plugin: connection-limiting -->

`rate-limiting` counts the requests that arrive, this plugin counts the ones that stay: a client that keeps many slow requests or
streams open uses up your API without ever passing a quota.

```yaml
plugins:
  - name: connections
    plugin: connection-limiting
    config:
      connections: 100
```

<!-- settings: connection-limiting -->

A stream or a WebSocket connection counts as long as it is open, for one to two hours at most. With HTTP/2, one connection carries
several requests: each of them counts. An IPv6 address is counted with its whole /64.

Behind a load balancer, set [`SOAIG_TRUSTED_PROXIES`](../operations.md#behind-a-load-balancer) first. Without it, every client has
the same address.

| Answer | Reason |
| --- | --- |
| 429 `too_many_connections` | The address has too many requests in progress |

See also how to [protect your APIs from DDoS attacks](../ddos.md).

## response-cache

<!-- plugin: response-cache -->

Your API works less, and your clients wait less.

```yaml
plugins:
  - name: catalog-cache
    plugin: response-cache
    service: catalog
    config:
      ttl: 60
```

<!-- settings: response-cache -->

The answers 200, 301 and 308 to a GET are kept. There are two ways to say for how long:

| Configuration | How long an answer is kept |
| --- | --- |
| `ttl: 60` | The duration that your API gives in `Cache-Control` or `Expires`, or 60 seconds when it gives none |
| `ttl: 60` and `force_ttl: true` | Always 60 seconds, even when your API gives another duration or answers `no-cache` |

An answer with `Cache-Control: no-store` or `private`, or with a cookie, is never kept, even with `force_ttl`. `Vary` is always
respected. The client receives the `Cache-Control` of your API, unchanged.

The response header `Cache-Status` tells what happened: `Soaig; hit` when the answer comes from the cache.

By default, an answer only goes back to the client that asked for it: the same consumer, with the same headers `Authorization`
and `Cookie`. When your API gives everyone the same answers, `per_client: false` shares them. The clients still need their key,
and their quotas still count.

A POST, PUT, PATCH or DELETE that your API accepts forgets the answers of the same address, when it uses the same route.

!!! warning "When your API checks a key by itself"
    If your API reads a key in another header, such as `X-API-Key`, add this header to `vary_headers`. Without it, a client could
    receive the answer of another.

Each gateway has its own cache, which a restart empties. A change that goes through one gateway leaves the others with the old
answer until it expires. `SOAIG_CACHE_SIZE` limits the memory for all the answers of a gateway, `64m` by default: once it is
full, the ones that were not used for the longest time leave first.

## compression

<!-- plugin: compression -->

This plugin is not in the image of the gateway, which stays small. An administrator installs it from the [marketplace](../marketplace.md).
Its package brings the libraries of gzip, Brotli and Zstandard.

A text answer becomes smaller, and arrives sooner on a slow network: 2 to 15 times in [our measurements](#compression-cpu), depending on its
content.

```yaml
plugins:
  - name: catalog-compression
    plugin: compression
    service: catalog
    config:
      encodings: [zstd, br, gzip]
      level: balanced
```

<!-- settings: compression -->

The client says in `Accept-Encoding` what it can read. The gateway takes the encoding that it prefers, then the first one of your list.

An answer that your API already compressed goes through unchanged, and so do the errors and the answers with `Cache-Control: no-transform`.
The streams of events are only compressed when you add `text/event-stream` to `types`: each event still leaves at once.

[`response-cache`](#response-cache) keeps the answers as your API wrote them: each client receives the encoding that it accepts.

!!! warning "Answers that hold a secret"
    The size of a compressed answer can reveal a secret that it holds, when it also repeats a text of the request: this is the attack
    BREACH, against browsers. So the answers to the requests with a cookie or with `Authorization: Basic` are not compressed. Turn on
    `with_cookies` only when no answer holds both.

Every gateway must run version 0.12.0: an older one refuses a configuration that uses this plugin.

### Compression ratio and processor { #compression-cpu }

The gain mostly depends on the content: the more an answer repeats the same texts, the more it compresses. Here is the part of the size that
disappears at the level `balanced`, on real answers of public services:

| Answer | Size | `zstd` | `br` | `gzip` |
| --- | --- | --- | --- | --- |
| A version of a package, npm | 3.7 KB | −49% | −51% | −51% |
| A repository, GitHub | 7.3 KB | −76% | −77% | −77% |
| A package, PyPI | 10 KB | −62% | −64% | −63% |
| An HTML page, the home of soaig.org | 119 KB | −81% | −83% | −81% |
| A list of commits, GitHub | 114 KB | −83% | −82% | −82% |
| Every version of a package, npm | 453 KB | −90% | −91% | −88% |
| A list of issues, GitHub | 131 KB | −93% | −94% | −92% |

Compressing takes processor time from the gateway, so from the other requests. Here is what each level gives, and the time that
each answer takes on one core. The one of 2 KB is an invented list of orders, the two others are lists of issues of GitHub, among the answers
that compress the best:

| Encoding | Level | Answer of 2 KB | Answer of 32 KB | Answer of 723 KB | Memory for each answer in progress |
| --- | --- | --- | --- | --- | --- |
| `zstd` | `fast` | −76%, 0.022 ms | −91%, 0.043 ms | −94%, 0.54 ms | 0.3 MB |
| `zstd` | `balanced` | −76%, 0.025 ms | −91%, 0.048 ms | −94%, 0.56 ms | 0.5 MB |
| `zstd` | `small` | −77%, 0.032 ms | −92%, 0.23 ms | −95%, 2.4 ms | 2.8 MB |
| `br` | `fast` | −75%, 0.010 ms | −85%, 0.078 ms | −83%, 2.5 ms | 0.1 MB |
| `br` | `balanced` | −77%, 0.032 ms | −92%, 0.16 ms | −95%, 2.9 ms | 0.8 MB |
| `br` | `small` | −78%, 0.037 ms | −92%, 0.26 ms | −95%, 5.0 ms | 1.6 MB |
| `gzip` | `fast` | −75%, 0.023 ms | −89%, 0.053 ms | −92%, 1.4 ms | 0.3 MB |
| `gzip` | `balanced` | −76%, 0.027 ms | −91%, 0.089 ms | −93%, 2.1 ms | 0.3 MB |
| `gzip` | `small` | −76%, 0.030 ms | −91%, 0.16 ms | −94%, 4.2 ms | 0.3 MB |

The times only count the compression.

In the gateway, count what surrounds it too. With a single worker on one core, answers of 32 KB and the level `balanced`:

| Encoding | Answers per second | More processor for each answer | For 1,000 answers per second |
| --- | --- | --- | --- |
| Without the plugin | 19,400 | | |
| `zstd` | 5,600 | 0.13 ms | 0.13 core |
| `gzip` | 4,100 | 0.19 ms | 0.19 core |
| `br` | 2,400 | 0.36 ms | 0.36 core |

To estimate what you need, multiply this extra time by the number of compressed answers per second.

All these measurements come from a development machine (Intel Xeon at 2.1 GHz). They change with your processor and with your answers: compare
the lines with each other above all.

To spend less:

- leave `zstd` first in `encodings`: for a similar size, it takes the least time on the answers of 32 KB and more;
- keep the level `balanced`. `small` takes up to 5 times more time, for answers that are 12% smaller at best;
- bind the plugin to the routes with large answers, and raise `min_bytes` to let the small ones through;
- leave it out on a fast network, between your own services.

An answer that `response-cache` gives is compressed each time. A route without this plugin pays nothing.

## redirect

<!-- plugin: redirect -->

Use it to move the clients to HTTPS, or to a new host. The path and the query stay the same. This one covers the whole workspace:

```yaml
plugins:
  - name: https-only
    plugin: redirect
    config:
      scheme: https
```

<!-- settings: redirect -->

Give at least one of `scheme`, `host` and `port`. A request that is already at the right address goes on to your API. The plugin answers
before the authentication: the client is redirected without its key being checked.

A redirect protects the next request, not the first one: a key sent in HTTP has already crossed the network in clear.

!!! warning "Behind a load balancer that ends HTTPS"
    Set [`SOAIG_TRUSTED_PROXIES`](../operations.md#behind-a-load-balancer) first. Without it, the gateway sees every call as HTTP, and
    `scheme: https` redirects without end.

Every gateway must run version 0.10.0: an older one refuses a configuration that uses this plugin.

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

## pricing

<!-- plugin: pricing -->

Use it to share the cost of an API or of a model between teams, or to know what a partner owes you.

```yaml
plugins:
  - name: price-of-payments
    plugin: pricing
    service: payments
    config: { price: 0.012, currency: EUR }
  - name: price-for-acme
    plugin: pricing
    service: payments
    consumer: acme
    config: { price: 0.010, currency: EUR }
```

<!-- settings: pricing -->

Here, `acme` pays 0.010 for each call, and the others 0.012.

A call counts when your service received it and did not fail: a 4xx answer counts, a 5xx does not. The calls that the gateway
refuses do not count, nor those that a plugin such as `mock` or a cache answers. A call that is retried counts once.

Read the costs on the [page Costs of the portal](../portal.md#read-the-costs), or ask the [Admin API](../admin-api.md#state-of-the-platform) for
JSON or for a CSV file:

```bash
curl -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  "http://localhost:8001/v1/costs?month=2026-12&workspace=default&format=csv"
```

### Price the tokens of your models { #token-prices }

The calls that [`llm-proxy`](ai.md#llm-proxy) sends to a model cost what their tokens cost. Give the prices of your providers, for a
million tokens. These are examples: copy yours, in the currency of your contract.

```yaml
plugins:
  - name: price-of-ai
    plugin: pricing
    route: llm
    config:
      currency: USD
      token_prices:
        - { provider: openai, model: large-1, input: 2, cached_input: 0.2, output: 10 }
        - { provider: anthropic, model: large-2, input: 3, cached_input: 0.3, cache_write: 3.75, output: 15 }
        - { input: 5, output: 25 }
```

- `provider` is the service that answers, and `model` the name that this provider knows. After
  [a fallback](../ai-gateway.md#when-a-provider-fails), the price is the one of the provider that answered.
- The first line that fits applies. End with a line without provider and without model: it is the price of everything else. A model
  that no line fits counts for 0, and the logs of the gateway name it once.
- Without `cached_input` or `cache_write`, these tokens cost as much as the input.
- `price` adds an amount for each call. An answer of [`llm-cache`](ai.md#llm-cache) costs nothing.

Soaig comes with no price: check yours when a provider changes them.

### Set a budget { #cost-budget }

Some APIs are expensive. Give one a budget for the month, and choose what happens when it is spent:

```yaml
plugins:
  - name: price-of-maps
    plugin: pricing
    service: maps
    config: { price: 0.005, currency: EUR, budget: 200, over_budget: block, alert_at: 0.8 }
```

| `over_budget` | Once the budget is spent |
| --- | --- |
| `alert`, the default | The calls still pass |
| `block` | The gateways answer 429 with the code `budget_exceeded` until the next month, and your service receives nothing |

Soaig warns you when the part `alert_at` of the budget is spent, then when all of it is. With a mail server, the
warnings [leave by email](../monitoring.md#receive-an-email).

The budget covers what the plugin covers: a service, a route, a consumer or the whole workspace. Every call there counts, even
when another setting gives it another price. To limit an API and one of its consumers, use two plugins.

To let the calls pass before the end of the month, raise the budget or choose `alert`. The gateways follow within seconds.

- Counting takes [5 to 6% of the throughput](../performance.md#the-cost-of-three-other-plugins) of the gateway, for the calls that a budget covers.
- One gateway goes over the budget by the price of one call at most. Several gateways tell each other what they spent every 10
  seconds, and may go over it by what they spend meanwhile.
- When the control plane is down, each gateway goes on with the last total that it received and its own calls.
- An answer that comes from a cache or from `mock` costs nothing, and still passes.

### Give each user a budget { #consumer-budget }

Give each user a consumer and a key, then say in `consumer_budget` what each of them may spend in a month:

```yaml
plugins:
  - name: price-of-ai
    plugin: pricing
    route: llm
    config:
      currency: USD
      token_prices: [{ input: 5, output: 25 }]
      consumer_budget: 20
      over_budget: block
  - name: more-for-ann
    plugin: pricing
    route: llm
    consumer: ann
    config:
      currency: USD
      token_prices: [{ input: 5, output: 25 }]
      budget: 100
      over_budget: block
```

Here, each consumer may spend 20 USD, and `ann` 100. A plugin for one consumer replaces `consumer_budget` when it has the same route or
service, and a budget. It also replaces the prices: repeat them. Add `budget` to the first plugin to limit all the consumers together.

- The cost of a call is only known after the answer. The last call of a user may go over the budget, and the next one is refused.
- The calls without consumer share one budget.
- Only the calls that `llm-proxy` serves have the price of their tokens. The ones that a plugin makes to a model by itself do not count.
- Update your gateways before you use it: an older one does not count the tokens, and does not limit each consumer.

To limit an amount of tokens instead of an amount of money, see [`token-budget`](ai.md#token-budget). It always refuses the calls over its
limit, when `pricing` only warns unless you choose `block`. A user may have both.

### What the figures are worth

It is an estimate, not an invoice:

- A gateway reports every 10 seconds, and once more when it stops. One that is killed loses the calls that it had not reported.
- A new price applies to the next calls. The month then has one line for each price.
- Months are in UTC, and nothing is rounded.
- A model has one price for each kind of token. A provider that has others, for long prompts or for images, bills another amount.
- When a client leaves in the middle of an answer, the provider may not say what it consumed. The gateway then counts an estimate.
- The costs stay when you delete a consumer, a route or a service. They go away with their workspace.

The plugin needs the control plane. In standalone mode, only `block` works: each gateway counts alone, since its start.
