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

### Choose what to keep

Without `rules`, the plugin keeps all these answers. Here, the account and the basket are never kept, and the images are kept
for an hour:

```yaml
config:
  ttl: 60
  ignore_query_names: ["utm_*", fbclid]
  rules:
    - name: account
      conditions:
        - {field: REQUEST_FILENAME, operator: starts_with, values: [/account, /basket]}
      cache: false
    - name: images
      conditions:
        - {field: REQUEST_FILENAME, operator: wildcard, values: ["/products/*/image"]}
      ttl: 3600
```

The first rule whose conditions are all true decides, so their order counts. A rule without `conditions` is for every request:
put it last, with `cache: false`, to keep only what the rules before it choose.

The conditions are written as [the ones of `waf`](security.md#combine-several-conditions). One of the `values` is enough.

| Field | What it holds |
| --- | --- |
| `REQUEST_FILENAME` | The path |
| `ARGS:page` | A parameter of the URL |
| `REQUEST_HEADERS:accept` | A header |
| `REQUEST_COOKIES:session` | A cookie |

The operators are `equals`, `contains`, `starts_with`, `ends_with` and `wildcard`, where `*` stands for any text. Capital letters
count. Each one has its opposite, such as `not_equals`, which is also true when the field is absent.

A rule never keeps an answer that your API forbids to keep. The duration that your API gives comes before the `ttl` of a rule,
unless `force_ttl` is on. When a rule goes around the cache, `Cache-Status` says `Soaig; fwd=bypass`.

With `ignore_query_names`, `/catalog?utm_source=mail` and `/catalog` share an answer. Your API still receives every parameter: list
only the ones that never change its answer.

Update all your gateways to version 0.12.0 before you write rules. An older one ignores them, and keeps the answers that they
leave out.

### Who receives an answer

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

- Counting takes [5 to 6% of the throughput](../performance.md#version-070-is-as-fast-as-060) of the gateway, for the calls that a budget covers.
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
