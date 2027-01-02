---
title: "Security plugins: countries, WAF and bans"
description: "Protect your APIs with Soaig: allow or refuse addresses and countries, block the attacks with the rules of OWASP, ban those who insist."
---

# Security plugins

They stop what should never reach your API: an unwanted address or country, an attack, or someone who attacks again and again. To recognize your clients, see the
[access plugins](access.md).

## ip-restriction

<!-- plugin: ip-restriction -->

Use it to open an API to your offices or to the servers of a partner only.

```yaml
plugins:
  - name: offices
    plugin: ip-restriction
    service: orders
    config:
      allow: [192.0.2.7, 10.0.0.0/8]
```

<!-- settings: ip-restriction -->

At least one of the two is required. IPv4 and IPv6 are accepted. Behind a load balancer, set `SOAIG_TRUSTED_PROXIES` first,
see [Operating Soaig](../operations.md#behind-a-load-balancer): without it, every client has the address of the load
balancer.

| Answer | Reason |
| --- | --- |
| 403 `forbidden` | The address is in `deny`, or is not in `allow` |

## geoip

<!-- plugin: geoip -->

The database comes with the plugin: the gateways download nothing, and nobody else learns the addresses of your
clients.

```yaml
plugins:
  - name: countries
    plugin: geoip
    route: orders
    config:
      allow: [FR, BE, CH]
      never: [198.51.100.0/24]
      header_name: X-Country-Code
```

<!-- settings: geoip -->

A refused client gets a 403. Without any setting, the plugin refuses nobody: it only adds the field `country` to what
`http-log` and `fluent-bit` send.
The [portal](../portal.md#follow-the-traffic) shows the countries on a map.

The addresses of `never` always pass, whatever their country: a partner abroad, or your monitoring.

`XX` stands for the addresses without a known country, such as the private ones. An `allow` list refuses them: add `XX` to it
if your own services call the route from a private network.

Behind a load balancer, set `SOAIG_TRUSTED_PROXIES` first, see [Operating Soaig](../operations.md#behind-a-load-balancer).
Otherwise every client has the address of the load balancer.

The database, [user-country](https://github.com/sapics/ip-location-db), dates from the day when this version of the plugin was built. To use a
newer one, or the one of MaxMind, DB-IP or IPinfo, give its file to the gateway in `SOAIG_GEOIP_DATABASE`. The gateway
applies a new file within a minute, without restart. The
[page of the plugin](https://github.com/soaig-org/soaig-marketplace/blob/main/plugins/geoip/README.md) has the commands.

!!! note "What to expect"
    The country of an address is a guess, and a VPN changes it. Do not rely on it alone to protect something.

## scheduler

<!-- plugin: scheduler -->

Use it to close a back office at night and at the weekend, or an API during its weekly maintenance.

```yaml
plugins:
  - name: office-hours
    plugin: scheduler
    service: back-office
    config:
      timezone: Europe/Paris
      closed:
        - days: [saturday, sunday]
        - days: [monday, tuesday, wednesday, thursday, friday, saturday, sunday]
          from: "20:00"
          to: "08:00"
```

Here the back office is open from Monday to Friday, from 08:00 to 20:00. Sunday is also in the second list, so that Monday
opens at 08:00 and not at midnight.

<!-- settings: scheduler -->

The hours are the ones that people read on the clock of the time zone: 08:00 stays 08:00 in summer and in winter. Put them
between quotes. A route with its own `scheduler` follows this one, and not the one of its service.

| Answer | Reason |
| --- | --- |
| 503 `closed` | The API is closed. `Retry-After` gives the seconds until it opens |

- **What has started goes on.** A stream or a WebSocket connection stays open until its end.
- **The same hours come back each week.** For a public holiday, turn the route off in the portal.

The plugin asks for Soaig 0.11.0 or later.

## csp

<!-- plugin: csp -->

Use it for a website: its Content Security Policy tells the browsers where a page may load its scripts, styles and images from. A
script that an attacker adds to a page then does not run.

```yaml
plugins:
  - name: shop-policy
    plugin: csp
    route: shop
    config:
      mode: report
      policy:
        default-src: [self]
        img-src: [self, "data:", https://images.example.com]
        object-src: [none]
        base-uri: [self]
        frame-ancestors: [none]
```

<!-- settings: csp -->

1. Start with the mode `report`, which blocks nothing. Use the site for a few days, with its rare pages.
2. Read in the logs of the gateway what the policy would block:
   `csp: img-src would block https://cdn.example.com on https://shop.example.com/cart`.
3. Add the sources that you know to the policy.
4. Change the mode to `block`. The reports go on.

The words have no quotes: the plugin adds them. A wrong word, which browsers would ignore, is refused when you save.

Browsers send their reports to `/csp-reports`, after the path of the route, without a key. The route must accept the method `POST`.
The metric `soaig_csp_reports_total` counts them, and `http-log` sends them in the field `csp`. Anybody can send a false report:
check a source before you allow it.

- **One policy at a time.** While you try a new one in the mode `report`, the old one does not block.
- **No nonce.** A policy that needs one must come from the service, which writes the pages.
- **The policy of the service stays.** Browsers then apply both, unless you turn on `replace`.

The plugin asks for Soaig 0.10.0 or later.

## waf

<!-- plugin: waf -->

It recognizes attacks such as SQL injections and scripts. The rules are the [OWASP Core Rule Set](https://coreruleset.org), run
by [zentinel-modsec](https://crates.io/crates/zentinel-modsec), an engine in Rust. Both come with the plugin.

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config:
      mode: detect
```

<!-- settings: waf -->

| Answer | Reason |
| --- | --- |
| 403 `request_blocked` | The score of the request reached the `threshold` |
| 400 `bad_request` | The body is not what its type says, such as JSON that does not end |
| 413 `request_too_large` | The body is over `max_body_size`, or holds more than 1000 values. `on_large_body: pass` accepts it |
| 503 `waf_unavailable` | The engine did not answer in time. `on_failure: pass` lets the request go |

With `detect`, the gateway refuses nothing.

### Turn it on without breaking anything

Start with `detect` and open the page **Security** of the [portal](../portal.md#read-what-the-waf-finds). When a harmless
request is taken for an attack, ignore the rule from there, then change to `block`. The logs of the gateway also give the
number of the rule and the field, to write the exception yourself:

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

### Add your own rules

The rules of OWASP only change with the version of the plugin. Add your own beside them, in the portal or in YAML:

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config:
      rules:
        - { name: scanner, field: "REQUEST_HEADERS:user-agent", pattern: "(?i)sqlmap|nikto" }
        - { name: links, field: "ARGS:json.items.*.note", pattern: "https?://", score: 3 }
```

A rule adds its `score` to the ones of OWASP when its `pattern`, a [regular expression](https://pkg.go.dev/regexp/syntax),
is in the `field`:

| Field | What it holds |
| --- | --- |
| `ARGS` | Every parameter of the URL and of the body. `ARGS:comment` is one of them, and the ones of a JSON body start with `json.` |
| `REQUEST_FILENAME` | The path, decoded: `%20` is a space |
| `QUERY_STRING` | What follows the `?`, as the client wrote it |
| `REQUEST_HEADERS`, `REQUEST_COOKIES` | Every header or cookie, or one of them with `:name` |
| `XML` | The texts and the attributes of an XML body |

A pattern that would take too much memory, such as `\pL{0,100}`, is refused when you save it.

### Combine several conditions

In place of `field` and `pattern`, a rule can have up to 5 `conditions`. It matches when all of them are true. Here, the
pages of the administrators are only for the office, and each write needs a header:

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config:
      rules:
        - name: admin-outside-the-office
          conditions:
            - { field: REQUEST_FILENAME, operator: starts_with, values: [/admin] }
            - { field: CLIENT_IP, operator: in_range, values: [10.0.0.0/8], not: true }
        - name: write-without-token
          conditions:
            - { field: REQUEST_METHOD, operator: equals, values: [POST, PUT, DELETE] }
            - { field: "REQUEST_HEADERS:x-csrf-token", operator: matches, values: ["."], not: true }
```

One of the `values` is enough. With `not: true`, the condition is true when none of them is found, and so when the field is
absent. For "or" between two fields, write two rules.

| Operator | The field |
| --- | --- |
| `equals`, `contains`, `starts_with`, `ends_with` | Is, contains, starts or ends with the text. Capital letters count |
| `matches` | Contains the regular expression, a single one. Start it with `(?i)` to ignore the case |
| `in_range` | Is one of the addresses, such as `192.0.2.7` or `10.0.0.0/8`. Only for `CLIENT_IP` |

The conditions read the fields above, and two more: `REQUEST_METHOD` and `CLIENT_IP`, the address of the client.

Update all your gateways before you write conditions. An older one cannot read them: it no longer inspects the route, and
`on_failure` says what happens to the requests.

### What to expect

- An inspection [takes time](../performance.md#the-impact-of-the-waf), more with a large body. Turn the plugin on where it is
  useful, and measure.
- Only JSON, XML and forms are accepted at first. For the other types, such as PDF, add the exception `{ rule: 920420 }`.
- The routes with this plugin share one engine. Add [`rate-limiting`](traffic.md#rate-limiting) to them, and lower
  `max_body_size` to what they need: many large bodies at once can keep the engine busy.
- If you raise `max_body_size`, raise `timeout` too.
- The gateway keeps the compiled rules of 32 different lists of `exceptions`. With more of them in use, inspections become
  slow: give the same list to several routes.
- A rule of OWASP names the first field where it matches. After an exception for this field, it may name another one.
- The rules read less of some places: the attributes of an XML document, the content of an uploaded file, and a JSON body
  announced as a form.
- The answers of your APIs are not inspected. For a WebSocket, only the request that opens the connection is.
- Prompts often speak of code and commands, which look like attacks. Leave the routes of your models out.
- [`http-log`](observability.md#http-log) and [`fluent-bit`](observability.md#fluent-bit) send what was found with the request.
  The metrics `soaig_waf_requests_total` and `soaig_waf_duration_seconds` count the requests and their inspection time.

## request-validator

<!-- plugin: request-validator -->

[`waf`](#waf) looks for attacks. This plugin only lets through what the API expects, from its OpenAPI 3 document.

```yaml
plugins:
  - name: orders-validator
    plugin: request-validator
    service: orders
    config:
      mode: block
      document:
        openapi: 3.1.0
        paths:
          /orders:
            post:
              requestBody:
                required: true
                content:
                  application/json:
                    schema:
                      type: object
                      required: [quantity]
                      additionalProperties: false
                      properties:
                        quantity: { type: integer, minimum: 1 }
```

<!-- settings: request-validator -->

Here `POST /orders` with `{"quantity": 0}` never reaches the service. The client receives:

```json
{"error": {"code": "invalid_request", "message": "body.quantity must be at least 1."}}
```

### Give your document

The portal takes the document in JSON, and a configuration file can hold it in YAML. With the Admin API and [jq](https://jqlang.org/):

```bash
jq '{name: "orders-validator", plugin: "request-validator", service: "orders", config: {document: .}}' openapi.json \
  | curl -X POST http://localhost:8001/v1/workspaces/default/plugins -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d @-
```

Clients call the paths of the document after the path of its first server: `/v1` for `https://api.example.com/v1`. If your route adds
another prefix, give it in `base_path`. When the API changes, give the new document.

### Start without refusing

By default, in the mode `detect`, everything passes. The logs of [`http-log`](observability.md#http-log) and
[`fluent-bit`](observability.md#fluent-bit) have a field `validation` for each request that does not suit the document. It never holds a value
sent by the client. Correct the document or the clients, then choose the mode `block`.

| Answer in the mode `block` | Reason |
| --- | --- |
| 404 `unknown_operation` | The path is not in the document |
| 405 `method_not_allowed` | The path does not have this method |
| 400 `invalid_request` | A parameter or the JSON body does not suit the document, or needs too much work to be checked |
| 415 `unsupported_media_type` | The operation does not take this type of body |
| 413 `request_too_large` | The JSON body is over `max_body_size` |
| 500 `request_not_checked` | The plugin does not understand this part of the document. The error log of the gateway says why |

### What it does not check

- The answers of the service, and the credentials that the document asks for: use [`key-auth`](access.md#key-auth), [`jwt`](access.md#jwt)
  or [`oidc`](access.md#oidc).
- The content of a form, of a file or of XML: only the type of the body is checked.
- Formats such as `email`. It checks `date`, `date-time`, `uuid`, `ipv4`, `ipv6` and `int32`.
- A document in several files: put them together first.

Browsers send `OPTIONS` before some calls: add [`cors`](traffic.md#cors), which answers first, or describe this method.

## ban

<!-- plugin: ban -->

The plugin [`waf`](#waf) refuses the attacks one by one, this one closes the door to the addresses that insist.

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

<!-- settings: ban -->

For the attacks, both plugins must run on the route that is attacked, with `waf` in the mode `block`. The ban applies to every
route of the workspace where `ban` runs, with a 403 and the code `address_banned`. The page **Security** of the portal lists the banned
addresses, and lifts a ban.

!!! warning "Before you turn it on"
    - Behind a load balancer, set [`SOAIG_TRUSTED_PROXIES`](../operations.md#behind-a-load-balancer). Without it, every client has
      the same address.
    - Many people may share one address, such as those of a company: put the ones you cannot refuse in `never`.
    - An IPv6 address is banned with its whole /64.
    - Without [Redis or Valkey](../operations.md#quotas-shared-between-gateways), each gateway counts and bans alone, and forgets
      its bans when it restarts.

### Ban the addresses that pass their limits

With `refusals`, the plugin also bans an address that goes on after many answers 429:

```yaml
plugins:
  - name: speed
    plugin: rate-limiting
    config:
      by: ip
      limits: [{ window: minute, limit: 600 }]
  - name: ban
    plugin: ban
    config:
      refusals: 1000
```

- Only the limits by address count: `by: ip`, the requests without consumer, and
  [`connection-limiting`](traffic.md#connection-limiting). A consumer over its quota is never banned for it.
- There is no default number. A program with a mistake may repeat its requests: start high.
- AbuseIPDB must confirm this ban too, if you ask it, but such an address is never reported.

See also how to [protect your APIs from DDoS attacks](../ddos.md).

### Ask AbuseIPDB first

This option is off by default. [AbuseIPDB](https://www.abuseipdb.com) is a public list of the addresses that attack. Create an
API key there, put it in a file of `SOAIG_SECRETS_DIR/<workspace>`, and give the name of the file in `secret`.

What leaves your gateway:

- To ask: the address, and nothing else.
- To report, only if you set `report: true`: the address, the number of attacks and their period, and the kinds and numbers of the OWASP rules. Never a path, a
  value, a header, a token, nor the name of your own rules.
- The report leaves as soon as the address made enough attacks, even if its score does not confirm the ban.
  Everybody can read it.
- A private address is never sent.

No request waits for AbuseIPDB. When it does not answer, or when the quota of your account is used up, nobody is banned, and `waf`
still refuses the attacks. This was tried with a false server, not with the real service.

## under-attack

<!-- plugin: under-attack -->

For the time of an attack, the clients that have a key pass as usual, and the others are slowed down. Turn it on from the page
**Security** of the portal, with the button **Under attack…**, or in the configuration:

```yaml
plugins:
  - name: under-attack
    plugin: under-attack
    config:
      ends_at: "2030-01-31T18:00:00Z"
```

<!-- settings: under-attack -->

A client is known when [`key-auth`](access.md#key-auth) or [`jwt`](access.md#jwt) accepted it. With
`consumer_required: false`, a valid token is enough, even when it matches no consumer: if your identity provider lets anybody sign
up, an attacker can get one too. On a route that asks for no key, a client is also known when it sends a valid API key of the
workspace: give keys to your clients before you need them.

| The others | Answer |
| --- | --- |
| Send too many requests from one address | 429 `under_attack` |
| Send too many requests, all the addresses together | 503 `under_attack` |
| Send any request, with `refuse: true` | 503 `under_attack` |

It stops at `ends_at`, on the clock of each gateway, even when the control plane is down. Without `ends_at`, it stops when you turn
it off. Each gateway counts alone.

Behind a load balancer, set [`SOAIG_TRUSTED_PROXIES`](../operations.md#behind-a-load-balancer) first. Without it, every client has
the same address.

## siem

<!-- plugin: siem -->

The attacks and the refused accesses reach the product that your security team watches.

```yaml
plugins:
  - name: siem
    plugin: siem
    config:
      url: https://splunk.example.com:8088/services/collector/event
      format: splunk
      secret: splunk
```

<!-- settings: siem -->

Bodies, query parameters and keys are never sent. The guide [Security events for a SOC](../siem.md) tells what each event holds, and how
the control plane sends the sign-ins and the changes.
