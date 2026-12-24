---
title: "Licenses of the plugins"
description: "The license of the official Soaig plugins, and the third-party rules, data and libraries that each one uses, with their licenses."
---

# Licenses of the plugins

The official plugins are under the [Apache 2.0 license](https://github.com/soaig-org/soaig-core/blob/main/LICENSE), like the rest
of Soaig. Three of them bring rules, data or an engine that come from other projects. These parts keep their own license, and all
of them can be distributed with Soaig.

## Plugins with third-party parts

| Plugin | Part | Role | License |
| --- | --- | --- | --- |
| [`waf`](security.md#waf) | [OWASP Core Rule Set](https://github.com/coreruleset/coreruleset) | Rules that recognize the attacks | Apache 2.0 |
| `waf` | [zentinel-modsec](https://crates.io/crates/zentinel-modsec) | Engine that runs the rules | Apache 2.0 |
| `waf` | [libinjection](https://github.com/libinjection/libinjection), ported to Rust in this engine | Finds SQL injections and scripts | BSD 3-Clause |
| `waf` | `unicode.mapping` of [ModSecurity](https://github.com/owasp-modsecurity/ModSecurity) | Table of characters | Apache 2.0 |
| [`data-mapper`](transformation.md#data-mapper) | [jaq](https://github.com/01mf02/jaq) | Runs the jq filters | MIT |
| [`geoip`](security.md#geoip) | [user-country](https://github.com/sapics/ip-location-db) | Countries of the addresses | PDDL 1.0, public domain |

The engines of `waf` and `data-mapper` are written in Rust and use smaller libraries, all under permissive licenses.
[`THIRD_PARTY.md`](https://github.com/soaig-org/soaig-core/blob/main/THIRD_PARTY.md) lists each of them.

## All the other plugins

They add no part from another project. Like the gateway itself, they run on these ones:

| Part | Role | License |
| --- | --- | --- |
| [OpenResty](https://openresty.org) and its Lua libraries | Runs the gateway and its plugins | BSD and MIT |
| [OpenSSL](https://www.openssl.org) | Encryption and signatures | Apache 2.0 |
| [lua-resty-http](https://github.com/ledgetech/lua-resty-http) | Calls to other services | BSD 2-Clause |

## What you add yourself

- **Another database of countries**, in `SOAIG_GEOIP_DATABASE`: the ones of MaxMind, DB-IP or IPinfo have their own conditions.
  Soaig does not distribute them.
- **An outside service**, such as a model provider or AbuseIPDB: its terms of use apply to your account.
- **A community plugin**: its author chooses its license. Read it before you install the plugin.
