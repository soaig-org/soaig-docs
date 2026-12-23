---
title: "Security plugins: addresses and WAF"
description: "Protect your APIs with Soaig: allow or refuse addresses, then detect and block the attacks with the rules of OWASP."
---

# Security plugins

They stop what should never reach your API: an unwanted address, or an attack. To recognize your clients, see the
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

## waf

<!-- plugin: waf -->

It recognizes attacks such as SQL injections and scripts. The rules are the [OWASP Core Rule Set](https://coreruleset.org), run
by [Coraza](https://coraza.io) inside the image of the gateway. There is nothing else to install.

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

The rules of OWASP only change with the image of the gateway. Add your own beside them, in the portal or in YAML:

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

### What to expect

- An inspection [takes time](../performance.md#the-impact-of-the-waf), more with a large body. Turn the plugin on where it is
  useful, and measure.
- Only JSON, XML and forms are accepted at first. For the other types, such as PDF, add the exception `{ rule: 920420 }`.
- The routes with this plugin share one engine. Add [`rate-limiting`](traffic.md#rate-limiting) to them, and lower
  `max_body_size` to what they need: many large bodies at once can keep the engine busy.
- If you raise `max_body_size`, raise `timeout` too.
- The rules read less of some places: the attributes of an XML document and the content of an uploaded file.
- The answers of your APIs are not inspected. For a WebSocket, only the request that opens the connection is.
- Prompts often speak of code and commands, which look like attacks. Leave the routes of your models out.
- [`http-log`](observability.md#http-log) and [`fluent-bit`](observability.md#fluent-bit) send what was found with the request.
  The metrics `soaig_waf_requests_total` and `soaig_waf_duration_seconds` count the requests and their inspection time.
