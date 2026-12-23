---
title: "Plugins: JWT, rate limiting, CORS, OpenTelemetry"
description: "The official Soaig plugins and their settings, how plugins apply to a request and how to write your own in Lua."
---

# Plugins

Authentication, quotas, metrics: every policy of Soaig is a plugin. You enable the ones you need, and
the others do not run: this is how Soaig [stays light](architecture.md#small-on-purpose).

<!-- diagram: request -->

Twenty-five come with version 0.5.0. To connect them to Prometheus, Grafana or your identity provider, see
[Integrations](integrations.md).

<!-- diagram: plugins -->

## Access

### key-auth

Identifies the consumer from an API key.

| Setting | Default | Meaning |
| --- | --- | --- |
| `header_names` | `[X-API-Key]` | Headers that may carry the key, in order |
| `query_names` | `[]` | Query parameters that may carry the key. Off by default, because URLs end up in logs |
| `hide_credentials` | `true` | Removes the key before calling your API |

`soaigctl key` generates a key and its hash. Only the hash goes into the configuration.

#### Choose the header of the key

Clients send their key in `X-API-Key`, unless you give other names:

```yaml
plugins:
  - name: clients
    plugin: key-auth
    service: orders
    config:
      header_names: [X-Client-Key, Authorization]
```

- Your list replaces the default one: add `X-API-Key` to it if some clients still use it.
- The gateway reads the first header of the list that is present. If its key is wrong, it does not try the next one.
- With `Authorization`, both `Bearer <key>` and the key alone are accepted.
- The plugin applies to a service, a route or the whole workspace, so each API can have its own header.
- If you use [`fluent-bit`](#fluent-bit), add your header to its `hide` setting.

### jwt

Identifies the consumer from a signed token (JWT), checked with the public keys of its issuer.

| Setting | Default | Meaning |
| --- | --- | --- |
| `issuer` | required | Expected issuer, the `iss` claim |
| `jwks_uri` or `public_key` | required | Address of the public keys of the issuer, or one key in PEM format |
| `algorithms` | `RS256`, `ES256` | Accepted signatures, also `RS384`, `RS512`, `PS256`, `ES384` and `EdDSA` |
| `audiences` |  | Accepted audiences, the `aud` claim. Set it when the issuer serves several APIs |
| `resource` |  | Public address that people connect to. The AI applications then find the issuer and [sign people in](connect-ai-apps.md). Without `audiences`, the `aud` claim must hold it |
| `scopes` |  | Scopes that these applications ask the issuer for. They are not checked |
| `consumer_claim` | `sub` | Claim compared with the `custom_id` of the consumers |
| `consumer_required` | `true` | Refuses valid tokens that match no consumer |
| `leeway` | `10` | Seconds of clock difference to accept |
| `hide_credentials` | `false` | Removes the token before calling your API |

Tokens signed with a shared secret are not supported.

### acl

Allows or denies consumers according to their groups. At least one setting is required.

| Setting | Meaning |
| --- | --- |
| `allow` | Only consumers in one of these groups may pass |
| `deny` | Consumers in one of these groups are refused, even if `allow` lets them in |

### ip-restriction

Allows or denies addresses, such as `192.0.2.7` or `10.0.0.0/8`. At least one setting is required.

| Setting | Meaning |
| --- | --- |
| `allow` | Only these addresses may pass |
| `deny` | These addresses are refused, even if `allow` lets them in |

Behind a load balancer, set `SOAIG_TRUSTED_PROXIES` first, see [Operating Soaig](operations.md#behind-a-load-balancer).

### geoip

Finds the country of each client from its address. It allows or denies countries, and tells the country to your API and to your
logs. The database is in the image of the gateway: there is nothing to download, and nobody else learns the addresses of your
clients.

| Setting | Meaning |
| --- | --- |
| `allow` | Only these countries may pass, such as `FR` or `GB` |
| `deny` | These countries are refused, even if `allow` lets them in |
| `header` | Header that tells the country to your API. It replaces the one that the client sent |

```yaml
plugins:
  - name: countries
    plugin: geoip
    route: orders
    config:
      allow: [FR, BE, CH]
      header: X-Country-Code
```

A refused client gets a 403. Without any setting, the plugin refuses nobody: it only adds the field `country` to what
`http-log` and `fluent-bit` send.
The [portal](portal.md#follow-the-traffic) shows the countries on a map.

`XX` stands for the addresses without a known country, such as the private ones. An `allow` list refuses them: add `XX` to it
if your own services call the route from a private network.

Behind a load balancer, set `SOAIG_TRUSTED_PROXIES` first, see [Operating Soaig](operations.md#behind-a-load-balancer).
Otherwise every client has the address of the load balancer.

The database, [user-country](https://github.com/sapics/ip-location-db), dates from the day when the image was built. To use a
newer one, or the one of MaxMind, DB-IP or IPinfo, give its file to the gateway in `SOAIG_GEOIP_DATABASE`. The gateway
applies a new file within a minute, without restart. The
[page of the plugin](https://github.com/soaig-org/soaig-core/blob/main/plugins/geoip/README.md) has the commands.

!!! note "What to expect"
    The country of an address is a guess, and a VPN changes it. Do not rely on it alone to protect something.

### waf

Detects the attacks in the requests, such as SQL injections and scripts, then blocks them. The rules are the
[OWASP Core Rule Set](https://coreruleset.org), run by [zentinel-modsec](https://crates.io/crates/zentinel-modsec), an engine
in Rust, inside the image of the gateway. There is nothing else to install.

| Setting | Default | Meaning |
| --- | --- | --- |
| `mode` | `detect` | `detect` writes the attacks in the logs and lets them pass, `block` refuses them |
| `paranoia_level` | `1` | From 1 to 4. A higher level finds more attacks, and more harmless requests too |
| `threshold` | `5` | Score that makes a request an attack. A serious rule adds 5 points |
| `exceptions` | `[]` | Rules to ignore, everywhere or in one `field` |
| `rules` | `[]` | Your own rules: a `name`, a `field`, a `pattern` to find in it, and a `score` of 5 by default |
| `max_body_size` | `131072` | Largest body to inspect, in bytes |
| `on_large_body` | `refuse` | With `block`, a larger body gets a 413. `pass` accepts it without inspection |
| `on_failure` | `refuse` | With `block`, a request gets a 503 when the engine does not answer. `pass` accepts it |
| `timeout` | `2000` | Milliseconds to wait for the engine |

Start with `detect` and open the page **Security** of the [portal](portal.md#read-what-the-waf-finds). When a harmless request
is taken for an attack, ignore the rule from there, then change to `block`. The logs of the gateway also give the number of the
rule and the field, to write the exception yourself:

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config:
      mode: block
      exceptions:
        - { rule: 942100, field: "ARGS:json.items.*.note" }
```

The rules of OWASP only change with the image of the gateway. Add your own beside them, in the portal or in YAML:

```yaml
    config:
      rules:
        - { name: scanner, field: "REQUEST_HEADERS:user-agent", pattern: "(?i)sqlmap|nikto" }
        - { name: links, field: "ARGS:json.items.*.note", pattern: "https?://", score: 3 }
```

A rule adds its `score` to the ones of OWASP when its `pattern`, a [regular expression](https://pkg.go.dev/regexp/syntax),
is in the `field`. `ARGS` holds every parameter of the URL and of the body, `REQUEST_FILENAME` the path. The
[page of the plugin](https://github.com/soaig-org/soaig-core/blob/main/plugins/waf/README.md) lists the others. A pattern that
would take too much memory, such as `\pL{0,100}`, is refused when you save it.

An attack gets a 403 with the code `request_blocked`. `http-log` and `fluent-bit` send what was found with the request, and
the metrics `soaig_waf_requests_total` and `soaig_waf_duration_seconds` count the requests and their inspection time.

!!! note "What to expect"
    - An inspection [takes time](performance.md#the-impact-of-the-waf), more with a large body. Turn the plugin on where it is useful, and measure.
    - Only JSON, XML and forms are accepted at first. For the other types, such as PDF, add the exception
      `{ rule: 920420 }`.
    - The routes with this plugin share one engine. Add `rate-limiting` to them, and lower `max_body_size` to what they need:
      many large bodies at once can keep the engine busy.
    - If you raise `max_body_size`, raise `timeout` too. When an inspection takes longer than `timeout`, `on_failure` applies:
      with `block`, the request gets a 503.
    - The gateway keeps the compiled rules of 32 different lists of `exceptions`. With more of them in use, inspections become
      slow: give the same list to several routes.
    - A rule of OWASP names the first field where it matches. After an exception for this field, it may name another one.
    - The rules read less of some places: the attributes of an XML document, the content of an uploaded file, and a JSON body
      announced as a form.
    - The answers of your APIs are not inspected.
    - For a WebSocket, only the request that opens the connection is inspected, not the messages.
    - Prompts often speak of code and commands, which look like attacks. Leave the routes of your models out.

### ban

Refuses for a while the addresses that attack again and again. The plugin [`waf`](#waf) refuses the attacks one by one, this
one closes the door to the addresses that insist.

| Setting | Default | Meaning |
| --- | --- | --- |
| `attacks` | `10` | Number of attacks refused by `waf` after which an address is banned |
| `period` | `600` | Seconds during which they are counted |
| `duration` | `3600` | Seconds of the first ban. The next ones last twice as long each time |
| `max_duration` | `86400` | Longest ban, in seconds |
| `never` | `[]` | Addresses that are never banned: your offices, your partners, your monitoring |
| `private_addresses` | `false` | Also bans private addresses, such as `10.0.0.7` |
| `abuseipdb` | | Asks [AbuseIPDB](#ask-abuseipdb-first) before a ban. Off without it |

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config: { mode: block }
  - name: ban
    plugin: ban
    config:
      attacks: 10
      period: 600
      duration: 3600
      never: [198.51.100.0/24]
      abuseipdb: { secret: abuseipdb }
```

Both plugins must run on the route that is attacked, with `waf` in the mode `block`. The ban applies to every route of the
workspace where `ban` runs, with a 403 and the code `address_banned`. The page **Security** of the portal lists the banned
addresses, and lifts a ban.

!!! warning "Before you turn it on"
    - Behind a load balancer, set [`SOAIG_TRUSTED_PROXIES`](operations.md#behind-a-load-balancer). Without it, every client has
      the same address.
    - Many people may share one address, such as those of a company: put the ones you cannot refuse in `never`.
    - An IPv6 address is banned with its whole /64.
    - Without [Redis or Valkey](operations.md#quotas-shared-between-gateways), each gateway counts and bans alone, and forgets
      its bans when it restarts.

#### Ask AbuseIPDB first

This option is off by default. [AbuseIPDB](https://www.abuseipdb.com) is a public list of the addresses that attack. Create an
API key there, put it in a file of `SOAIG_SECRETS_DIR/<workspace>`, and give the name of the file in `secret`.

| Setting | Default | Meaning |
| --- | --- | --- |
| `secret` | required | Name of the file that holds your API key |
| `score` | `80` | The address is banned when its score on AbuseIPDB, from 0 to 100, reaches this one. `0` bans without asking |
| `report` | `true` | Reports the address to AbuseIPDB, where everybody can read it |

What leaves your gateway:

- To ask: the address, and nothing else.
- To report: the address, the number of attacks and their period, and the kinds and numbers of the OWASP rules. Never a path, a
  value, a header, a token, nor the name of your own rules.
- The report leaves as soon as the address made enough attacks, even if its score does not confirm the ban. Set `report: false`
  to send none.
- A private address is never sent.

No request waits for AbuseIPDB. When it does not answer, or when the quota of your account is used up, nobody is banned, and `waf`
still refuses the attacks. This was tried with a false server, not with the real service.

### upstream-auth

Calls a service with an account that stays in the gateway: an API token, a name and a password, or an OAuth 2.0
application. Your clients keep their Soaig key to use a SaaS, and never see its account.

| Setting | Default | Meaning |
| --- | --- | --- |
| `secret` | required | Name of the file that holds the token, the password or the client secret, in `SOAIG_SECRETS_DIR/<workspace>` |
| `header` | `Authorization` | Header that carries the credentials |
| `scheme` | `Bearer` in `Authorization` | Word before the token, such as `Token`. `none` for the token alone |
| `query` | | URL parameter that carries the token, in place of the header |
| `username` | | Name of the account, for a service that asks for a name and a password |
| `oauth2` | | `token_url`, `client_id`, `client_authentication`, `scopes` and `parameters`, to obtain a token with `client_credentials` |
| `hide_client` | `true` | Does not tell the service the address of the client nor the name of the consumer |

```yaml
plugins:
  - name: crm-account
    plugin: upstream-auth
    service: crm
    config:
      secret: crm
      oauth2:
        token_url: https://login.crm.example.com/oauth/token
        client_id: soaig
        scopes: [contacts.read]
```

The gateway renews the OAuth token before it expires. Add [`key-auth`](#key-auth) or [`jwt`](#jwt) on the same service:
without it, anybody who reaches the route uses your account. Bind the plugin to a consumer to give this one another account.

Cookies do not pass, in either direction: a session opened with your account would work without the gateway. An account for
each person, with their consent, is not supported.

## Traffic

### rate-limiting

Limits requests over sliding windows.

| Setting | Default | Meaning |
| --- | --- | --- |
| `limits` | required | One to four limits, each with a `window` (`second`, `minute`, `hour`, `day`) and a `limit`. They all apply |
| `by` | `consumer` | What is counted: `consumer`, `ip`, `header` or `route` |
| `header_name` | | Header to count by, when `by` is `header` |
| `shared` | `false` | Counts the requests of all the gateways together, see [Operating Soaig](operations.md#quotas-shared-between-gateways) |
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

### response-cache

Keeps the answers of a service in memory and gives them again for a while. Your API works less, and your clients wait less.

| Setting | Default | Meaning |
| --- | --- | --- |
| `ttl` | required | Seconds to keep an answer when your API does not say how long, up to a day. With `0`, only what your API allows is kept |
| `per_client` | `true` | Keeps the answers of each client apart |
| `vary_headers` | | Other request headers that change the answer, such as `X-Tenant` |
| `max_bytes` | `1048576` | Largest answer to keep, in bytes |
| `generation` | `1` | Raise this number to forget everything, on every gateway |

```yaml
plugins:
  - name: catalog-cache
    plugin: response-cache
    service: catalog
    config:
      ttl: 60
```

The answers 200, 301 and 308 to a GET are kept. Your API has the last word: `Cache-Control`, `Expires` and `Vary` are respected,
and an answer with a cookie is never kept. The response header `Cache-Status` tells what happened: `Soaig; hit` when the answer
comes from the cache.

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

### request-size-limiting

Refuses requests whose body is too large.

| Setting | Default | Meaning |
| --- | --- | --- |
| `max_bytes` | required | Largest body, in bytes |

The [limit of the service](operations.md#largest-request-body) applies in any case: this plugin can only go below it.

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

### pricing

Gives a price to each call, to know what each month costs by consumer, service, route and workspace.

| Setting | Default | Meaning |
| --- | --- | --- |
| `price` | required | Price of one call, such as `0.002`. With `0`, calls are counted and cost nothing |
| `currency` | `EUR` | Code of the currency, in three capital letters. Currencies are never converted: each one has its own total |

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

Here, `acme` pays 0.010 for each call, and the others 0.012.

A call counts when your service received it and did not fail: a 4xx answer counts, a 5xx does not. The calls that the gateway
refuses do not count, nor those that a plugin such as `mock` or a cache answers. A call that is retried counts once.

Read the costs on the [page Costs of the portal](portal.md#read-the-costs), or ask the [Admin API](admin-api.md#state-of-the-platform) for
JSON or for a CSV file:

```bash
curl -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  "http://localhost:8001/v1/costs?month=2026-12&workspace=default&format=csv"
```

It is an estimate, not an invoice:

- A gateway reports every 10 seconds, and once more when it stops. One that is killed loses the calls that it had not reported.
- A new price applies to the next calls. The month then has one line for each price.
- Months are in UTC, and nothing is rounded.
- The costs stay when you delete a consumer, a route or a service. They go away with their workspace.

The plugin needs the control plane, and has no effect in standalone mode.

## Transformation

### request-transformer

Changes the headers and the URL parameters of a request before it reaches your API.

| Setting | Meaning |
| --- | --- |
| `headers.remove` | Headers to remove |
| `headers.set` | Headers to add or replace |
| `query.remove` | Parameters to remove |
| `query.set` | Parameters to add or replace |

```yaml
plugins:
  - name: orders-version
    plugin: request-transformer
    route: orders
    config:
      headers:
        set: { X-Api-Version: "2" }
      query:
        remove: [debug]
```

The headers that the gateway writes itself, such as `Host` or `X-Forwarded-For`, are refused.

### response-transformer

Changes the headers of a response before it reaches the client.

| Setting | Meaning |
| --- | --- |
| `headers.remove` | Headers to remove |
| `headers.set` | Headers to add or replace |

### mock

Answers with a fixed response, without calling your API. Use it to work on an application before the API exists.

| Setting | Default | Meaning |
| --- | --- | --- |
| `status` | `200` | Status of the response, from 200 to 599 |
| `headers` |  | Headers of the response. A body is sent as `application/json`, unless you set `Content-Type` |
| `body` |  | Text of the response |
| `delay` | `0` | Milliseconds to wait before the answer, 60000 at most, to imitate a slow API |

```yaml
plugins:
  - name: orders-mock
    plugin: mock
    route: orders
    config:
      body: '{"id": 42, "status": "shipped"}'
      delay: 200
```

It runs last: authentication, quotas and CORS still apply. Each route gives a single answer.

## AI

The first three work together, in front of a model. [AI gateway](ai-gateway.md#llm-gateway) shows a complete
example.

### llm-proxy

Calls an LLM provider with a key that stays in the gateway, and counts the tokens.

With `paths`, the plugin needs no service and no route, and takes one setting, `providers`: the
[list of the providers](ai-gateway.md#what-soaig-creates-for-you), in the order to try them. On a service, it takes these:

| Setting | Default | Meaning |
| --- | --- | --- |
| `format` | required | `anthropic` for the Messages API, `openai` for OpenAI and every compatible service |
| `secret` | | Name of the file that holds the key, in `SOAIG_SECRETS_DIR/<workspace>` |
| `models` | all | Models that clients may call |
| `aliases` | | Names that clients may use in place of a model, such as `fast` |
| `stream_usage` | `true` | Asks for the consumption of the streams. Turn it off only for a service that refuses `stream_options` |
| `fallbacks` | | [Other providers](ai-gateway.md#when-a-provider-fails) to try when this one fails: 4 at most |

Only the calls whose tokens can be counted pass. The key would also open the files and the batches of your account:
those get a 404. A field written twice, or `Model` in place of `model`, gets a 400.

### token-budget

Gives each consumer an amount of tokens. Needs `llm-proxy`.

| Setting | Default | Meaning |
| --- | --- | --- |
| `budgets` | required | One to three budgets, each with a `window` (`day` or `month`, in UTC) and a number of `tokens`. They all apply |
| `weights` | `1` for each | How much a token counts: `input`, `cached_input`, `cache_write` and `output` |
| `expected_output` | `1000` | Output tokens held for a call while it runs |
| `alert_at` | | Part of the budget that writes a warning in the logs, such as `0.8` |
| `shared` | `false` | Counts the tokens of all the gateways together, see [Operating Soaig](operations.md#quotas-shared-between-gateways) |

Bind it to a consumer to give this one another amount:

```yaml
plugins:
  - name: budget-of-ann
    plugin: token-budget
    service: openai
    consumer: ann
    config:
      budgets:
        - { window: month, tokens: 20000000 }
```

Without `shared`, a gateway that restarts counts from zero.

### llm-cache

Gives again the answer of a model to a request that is exactly the same. The provider is not called, and the answer costs no
token. Needs `llm-proxy`.

| Setting | Default | Meaning |
| --- | --- | --- |
| `ttl` | required | Seconds to keep an answer, up to a week |
| `per_client` | `true` | Keeps the answers of each consumer apart, or of each IP address without one |
| `shared` | `false` | Shares the answers between the gateways, through [their Redis](operations.md#quotas-shared-between-gateways) |
| `max_bytes` | `1048576` | Largest answer to keep, in bytes |
| `generation` | `1` | Raise this number to forget everything, on every gateway |

```yaml
plugins:
  - name: openai-cache
    plugin: llm-cache
    service: openai
    config:
      ttl: 3600
```

It helps when the same request comes back: tests of an agent, embeddings of documents that did not change. It does not help a
conversation, where each message makes a new request. One more space also makes a new request: Soaig never compares the meaning
of two prompts, so a client never receives the answer to another question.

Streams are kept too, and come back as streams. An answer that was cut is never kept, nor a call where the provider runs its own
tools, such as a web search. A client that wants a new answer sends the header `Cache-Control: no-cache`.

With `shared`, the answers are in clear in Redis: protect it with a password and TLS. If Redis stops, the calls go on to the
provider.

### agent-guard

Stops an AI agent that turns in circles, or whose session goes on for too long. Needs `llm-proxy`.

| Setting | Default | Meaning |
| --- | --- | --- |
| `max_repeats` | `10` | Same tool called with the same arguments that many times in a row. `0` turns this check off |
| `session_header` | `X-Session-ID` | Header where the agent names its session |
| `max_calls`, `max_tokens` | | Calls and tokens that a session may use |
| `session_ttl` | `86400` | Seconds after which the limits of a session start again |
| `shared` | `false` | Counts the sessions of all the gateways together |

A client can leave its session out. To limit a client, use `token-budget`.

### mcp

Offers the operations of an API as tools for AI agents. The portal and `soaigctl tools` write its settings from an
OpenAPI document, see [AI gateway](ai-gateway.md#exposing-an-api-in-one-click).

| Setting | Default | Meaning |
| --- | --- | --- |
| `path` | `/mcp` | Where agents connect, after the path of the route |
| `base_path` | `/` | Path of the service that comes before the path of every tool |
| `instructions` | | Advice for the agents on how to use the tools |
| `allowed_origins` | | Websites whose pages may connect. Agents outside a browser are not concerned |
| `max_response_size` | `1048576` | Largest answer that a tool returns, in bytes |
| `tools` | required | The tools, 500 at most |

Each tool has a `name`, a `description`, a `method` (`GET` by default) and a `path` with its arguments between braces.
`input_schema` describes its arguments. `query` and `headers` say which arguments go there, and `body` which one is the
JSON body. `enabled: false` hides a tool from the agents. `view: data` shows its answer
[as a table or as fields](ai-gateway.md#a-table-instead-of-json) in the applications that support MCP Apps.

It is bound to a service or to a route. [Prometheus](#prometheus) counts the calls of each tool.

## Observability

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

### opentelemetry

Sends a trace of the requests to an OpenTelemetry collector, over OTLP/HTTP.

| Setting | Default | Meaning |
| --- | --- | --- |
| `endpoint` | required | Address for traces, such as `http://collector:4318/v1/traces` |
| `headers` |  | Headers to send, such as `Authorization` |
| `service_name` | `soaig` | Name of the gateway in the traces |
| `sampling_ratio` | `1` | Share of the traces to record, from 0 to 1. A trace started by the client keeps its own decision |
| `batch_size`, `flush_interval` | `200`, `1` | Largest batch, and seconds to wait before sending it |

### http-log

Sends the access log to an HTTP address, in batches, as a JSON array.

| Setting | Default | Meaning |
| --- | --- | --- |
| `url` | required | Address that receives the entries |
| `headers` |  | Headers to send, such as `Authorization` |
| `batch_size`, `flush_interval` | `200`, `1` | Largest batch, and seconds to wait before sending it |

### fluent-bit

Sends a summary of each request to the HTTP input of Fluent Bit, with the headers, parameters and bodies that you choose.

| Setting | Default | Meaning |
| --- | --- | --- |
| `url` | required | Address of the HTTP input. Its path becomes the tag |
| `headers` |  | Headers to send, such as `Authorization` |
| `include` | everything | What to add to the summary: `request_headers`, `query_parameters`, `request_body`, `response_headers`, `response_body`. `[]` sends the summary alone |
| `max_body_bytes` | `65536` | Longest part of each body to send, 262144 at most. `0` sends no body |
| `hide` |  | Headers and parameters to hide, on top of the usual ones |
| `batch_size`, `flush_interval` | `200`, `1` | Largest batch, and seconds to wait before sending it |

!!! warning "Bodies are sent as they are"
    The usual secrets in the headers and the parameters are hidden, such as `Authorization`, `Cookie` or `X-API-Key`.
    The bodies are not changed: they may hold passwords and personal data. Leave `request_body` and
    `response_body` out of `include` where it matters.

## Coming next

| Plugin | Planned for |
| --- | --- |
| OpenID Connect, mTLS, request validation, traffic split | v1.0 |
| [MCP proxy, your own MCP Apps](ai-gateway.md) | Planned |

## Where a plugin applies

A plugin can be bound to a whole workspace, to a service, to a route or to a consumer. A consumer can be
combined with a service or a route. Among the official plugins,
`waf`, `rate-limiting`, `request-size-limiting`, `pricing`, the two transformers, `mock`, `upstream-auth`, `llm-proxy`, `token-budget`, `agent-guard` and
the two caches accept a consumer. The AI plugins are never bound to a whole workspace.

When several levels have the same plugin, the most precise one wins: see [Order of the plugins](plugins/order.md).

## Writing a plugin

A plugin is a folder with three files. Start from
[soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template).

| File | Role |
| --- | --- |
| `handler.lua` | The code, which only uses the `soaig` module |
| `schema.json` | The JSON Schema of its settings, checked by the Admin API and the command line |
| `plugin.yaml` | Name, version, phases, priority, where it can be bound, `protocols` (`http` alone by default, add `grpc` if it needs no body), supported Soaig versions |

Put it in `/etc/soaig/plugins/<name>` and allow it on the gateway with `SOAIG_PLUGINS=bundled,<name>`.

!!! warning "A plugin is trusted code"
    Plugins run in the process of the gateway. Only load plugins you have reviewed or whose author you
    trust.
