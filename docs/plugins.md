---
description: "The official Soaig plugins, how plugins apply to a request and how to write your own in Lua."
---

# Plugins

Authentication, quotas, transformations, AI functions: every policy of Soaig is a plugin.

## Official plugins

| Plugin | What it does | Planned for |
| --- | --- | --- |
| `key-auth` | API token for each consumer, read from a header | v0.1 |
| `rate-limiting` | Quotas per consumer, group, IP or route | v0.1 |
| `jwt` | Checks a signed JWT and links it to a consumer | v0.1 |
| `acl` | Allows or denies a route by consumer group | v0.1 |
| `cors` | CORS headers and preflight requests | v0.1 |
| `ip-restriction` | Allowed or denied addresses | v0.1 |
| `request-size-limiting` | Refuses bodies that are too large | v0.1 |
| `request-transformer`, `response-transformer` | Adds, renames or removes headers and parameters | v0.1 |
| `correlation-id` | Request identifier passed on to your API and to the logs | v0.1 |
| `prometheus`, `opentelemetry`, `http-log` | Metrics, traces and access logs | v0.1 |
| `openid-connect`, `mtls-auth` | Identity from a provider or a client certificate | v1.0 |
| `request-validation` | Checks requests against the OpenAPI document | v1.0 |
| `proxy-cache`, `traffic-split` | Response cache, progressive rollout | v1.0 |
| `waf` | Web application firewall with the OWASP Core Rule Set | v1.0 |

The AI plugins are described in [AI gateway and MCP](ai-gateway.md).

## Which configuration applies

A plugin can be attached globally, to a service, to a route or to a consumer. The most specific
configuration wins: route and consumer together, then route, then service, then global.

## Writing a plugin

A plugin is a folder with three files:

| File | Role |
| --- | --- |
| `handler.lua` | The code, run at the phases the plugin declares |
| `schema.json` | The JSON Schema of its configuration, which the portal also uses to build the form |
| `plugin.yaml` | Name, version, phases, priority, permissions, supported Soaig versions |

[soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template) will provide the starting
point, with its tests.

!!! warning "A plugin is trusted code"
    Plugins run inside the gateway, and Lua does not isolate them from each other. Only load plugins
    you have reviewed or whose author you trust.
