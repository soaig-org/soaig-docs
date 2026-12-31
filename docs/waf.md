---
title: "Open source WAF inside your API gateway"
description: "The web application firewall of Soaig: the rules of OWASP, an engine in Rust, attacks shown in the portal. Detect first, then block. Open source."
---

# Web application firewall

Attacks stop before they reach your APIs. Soaig reads each request with the [OWASP Core Rule Set](https://coreruleset.org), run by an engine
in Rust. Both come with the plugin `waf`, which you install once from the [marketplace](marketplace.md#install-a-plugin).

<!-- diagram: waf-engine -->

[Turn it on](plugins/security.md#waf){ .md-button .md-button--primary }
[See the measurements](performance.md#the-impact-of-the-waf){ .md-button }

## What it finds

- **SQL injections**, scripts, and commands hidden in a request.
- **Paths that climb** to the files of the server, such as `../../etc/passwd`.
- **Scanners**, and requests that do not respect HTTP.
- **What you add**: your own rules, on a parameter, a header, a cookie or the body, with
  [several conditions](plugins/security.md#combine-several-conditions) if you need them.

It reads the address, the headers, and the bodies in JSON, XML and forms.

## Try it

This gateway protects httpbin.org. It needs Docker and nothing else. The first `docker run` installs the plugin from the
[marketplace](marketplace.md) in a volume, the second one starts the gateway:

```bash
cat > soaig.yaml <<'EOF'
format: soaig/v1
services:
  - { name: httpbin, protocol: https, host: httpbin.org }
routes:
  - { name: httpbin, service: httpbin, paths: [/httpbin] }
plugins:
  - { name: firewall, plugin: waf, route: httpbin, config: { mode: block } }
EOF
docker run --rm --user root -v soaig-plugins:/etc/soaig/plugins --entrypoint soaigctl \
  ghcr.io/soaig-org/soaig-gateway:0.12.0 plugin install waf
docker run --rm -p 8000:8000 -e SOAIG_CONFIG=/soaig.yaml -e SOAIG_PLUGINS=bundled,waf \
  -v "$PWD/soaig.yaml:/soaig.yaml:ro" -v soaig-plugins:/etc/soaig/plugins:ro ghcr.io/soaig-org/soaig-gateway:0.12.0
```

Then, in another terminal, a usual request and an attack. The second one gets a `403`:

```bash
curl -i "http://localhost:8000/httpbin/get?search=shoes"
curl -i "http://localhost:8000/httpbin/get?search=1%27%20OR%20%271%27=%271"
```

## Detect first, then block

1. **Detect.** By default, the firewall refuses nothing. It tells what it would have refused.
2. **Read.** The portal shows the rules that match the most and the last suspicious requests. Ignore a rule for a harmless field in two
   clicks.
3. **Block.** Change `mode` to `block` when only attacks are left.

<!-- screenshot: attacks | The attacks on the catalog: the rules that match the most, and the last suspicious requests -->

The values of the fields never leave the gateway. [How to read this page](portal.md#read-what-the-waf-finds).

## Fast, and honest about its cost

The engine in Rust inspects 4 to 11 times more requests than the one of version 0.4.0, on one CPU.

| On one CPU | `GET` | `POST`, 10 JSON objects |
| --- | --- | --- |
| Requests inspected per second, at full load | 13,669 | 3,291 |
| Time added to a request, at low load | 0.05 ms | 0.3 ms |

A WAF costs computing time all the same: at full load, this is a large part of what the gateway can do without it. This is why you turn
it on [route by route](performance.md#what-to-do-with-it). A route without the plugin does not go through the engine, which only starts
when a route needs it.

Its engine takes about 70 MB of memory at most in our measurements, from 64 to 5,000 connections.

## With the other protections

| To stop | Use |
| --- | --- |
| An address that attacks again and again | [`ban`](plugins/security.md#ban), on the advice of AbuseIPDB if you want |
| The countries where you have no client | [`geoip`](plugins/security.md#geoip) |
| Too many requests | [Quotas](plugins/traffic.md#rate-limiting) and [limits by address](plugins/traffic.md#connection-limiting) |
| A flood from many addresses | The mode [under attack](plugins/security.md#under-attack) |

## What it does not do

- It does not read the answers of your APIs, nor the messages of a WebSocket, nor gRPC calls.
- It recognizes known kinds of attacks. It does not replace the updates of your software, nor a review of your code.
- The routes of your AI models are better without it: prompts often look like attacks.

[All its settings, your own rules and its limits](plugins/security.md#waf)
