---
description: "What Soaig does: API management, security, observability, admin portal and AI gateway, with the phase in which each feature arrives."
---

# Features

The last column gives the phase in which each feature arrives. Nothing is released yet, see the
[roadmap](roadmap.md).

## API management

| Feature | What it does | Planned for |
| --- | --- | --- |
| Services and routes | Routing by host, path, method and header to your upstream APIs | v0.1 |
| Load balancing | Several targets per service, health checks, retries | v0.1 |
| Consumers | One identity per client of your APIs, with groups | v0.1 |
| Live configuration | A new configuration is swapped in without restarting or dropping a request | v0.1 |
| Standalone mode | One gateway container and one file, without control plane or database | v0.1 |
| Workspaces | One space per team or environment | v1.0 |
| Declarative configuration | YAML versioned in Git, diff and dry run before applying, rollback | v1.0 |

## Security and traffic

| Feature | What it does | Planned for |
| --- | --- | --- |
| API tokens | Several tokens per consumer, with expiry and rotation without downtime | v0.1 |
| Rate limiting | Quotas per consumer, group, IP or route, over several time windows at once | v0.1 |
| JWT, ACL, CORS, IP restriction | The usual controls, each one a [plugin](plugins.md) | v0.1 |
| OpenID Connect and mTLS | Identity from your provider or from a client certificate | v1.0 |
| Request validation | Only what the OpenAPI document describes gets through | v1.0 |
| WAF | Optional, with the OWASP Core Rule Set, in detection or blocking mode | v1.0 |

## Observability

| Feature | What it does | Planned for |
| --- | --- | --- |
| Prometheus and OpenTelemetry | Metrics, traces and logs, sent after the response | v0.1 |
| Fleet view | State, latency and worker load of each gateway, live | v1.0 |

## Admin portal

A web application, served by the control plane and turned off with one setting. It only uses the
public Admin API, so everything it does can be scripted.

| Feature | What it does | Planned for |
| --- | --- | --- |
| Management | Services, routes, consumers and plugins, with the equivalent API call and YAML | v1.0 |
| History | Diff and rollback of each change | v1.0 |
| Assistant | Describe a change, review the diff, approve. It never has more rights than you | Phase 3 |

## AI gateway

| Feature | What it does | Planned for |
| --- | --- | --- |
| REST to MCP | An API with an OpenAPI document becomes an MCP server | Phase 3 |
| MCP proxy | Authentication, quotas and logs in front of existing MCP servers | Phase 3 |
| LLM gateway | One entry point to several providers, with fallback and budgets | Phase 3 |

More in [AI gateway and MCP](ai-gateway.md).
