---
title: "API gateway features: security, routing, metrics"
description: "What Soaig does today and what comes next: API management, security, observability, admin portal and AI gateway."
---

# Features

**Available** means that the feature works in
[version 0.12.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.12.0). For the others, the last
column gives the planned step, see the [roadmap](roadmap.md).
Available does not mean ready for production: Soaig will not be before version 1.0.

## API management

| Feature | What it does | Status |
| --- | --- | --- |
| Services and routes | Routing by host, wildcard, path, exact or prefix, method, header, and [HTTP or HTTPS](configuration.md#which-route-takes-a-request) | Available |
| Load balancing | Weights, [timeouts and retries](operations.md#timeouts-and-retries) by service or route, connection reuse, streams and WebSocket | Available |
| gRPC | [Services and methods](operations.md#grpc-services), streams in both directions, errors of gRPC | Available |
| Live configuration | A new configuration is applied within seconds, without dropping requests | Available |
| Declarative files | YAML kept in Git, with a dry run | Available |
| Workspaces | A separate configuration for each team, with [the plugins that you allow](admin-api.md#choose-the-plugins-of-a-workspace) and [someone to contact](portal.md#choose-who-to-contact) | Available |
| Clusters | Gateways that only receive the [workspaces of their project](deployment.md#separate-the-projects) | Available |
| Helm chart | [Installation on Kubernetes](deployment.md#install-the-chart), 1.30 or later | Available |
| Kubernetes Ingress | The [`Ingress` objects](kubernetes-ingress.md) of a cluster, with their certificates and the plugins of Soaig. | Available |
| Kubernetes Gateway API | The [`Gateway` and `HTTPRoute` objects](kubernetes-ingress.md#gateway-api) of a cluster, in a first version. Off by default | First version |
| Simple installation | A gateway [joins with a token](deployment.md#2-start-a-gateway), without a certificate to copy, and a link creates the [first administrator](portal.md#sign-in) | Available |
| Standalone mode | A gateway and a file, without control plane or database | Available |
| Health checks | Targets that fail get no traffic until they recover | Available |
| Circuit breaker, TCP services | | Planned |
| Admin portal | [Web interface](portal.md) to see the traffic and edit the configuration | Available |

## Security and traffic

| Feature | What it does | Status |
| --- | --- | --- |
| API keys | Several keys per consumer, with an expiry date. Only their hash is stored | Available |
| JWT | Tokens checked with the public keys of their issuer | Available |
| OpenID Connect | [Tokens checked and people signed in](plugins/access.md#oidc) with your provider, from its address alone | Available |
| Webhooks | Webhooks from GitHub, Stripe and Slack [checked with their signature](plugins/access.md#webhook-signature), before your service receives them | Available |
| IP restriction | Addresses allowed or denied | Available |
| Countries | Clients [allowed or denied by country](plugins/security.md#geoip), without calling another service | Available |
| Opening hours | An API [closed at given hours of the week](plugins/security.md#scheduler), in your time zone | Available |
| Web application firewall | Attacks [detected, then blocked](waf.md), with the rules of OWASP and [yours](plugins/security.md#combine-several-conditions) | Available |
| Request validation | Requests [compared with the OpenAPI document](plugins/security.md#request-validator) of the API, and refused when they do not suit it | Available |
| Bans | Addresses that attack, or pass their limits, again and again [refused for a while](plugins/security.md#ban), on the advice of AbuseIPDB if you want | Available |
| Under attack | For the time of an attack, the clients with a key pass and the others are [slowed down or refused](plugins/security.md#under-attack). It stops by itself | Available |
| Accounts of a SaaS | Your clients use [a service with an account](plugins/access.md#upstream-auth) that stays in the gateway: API token, password or OAuth | Available |
| Groups | Routes allowed or denied by consumer group | Available |
| Rate limiting | Quotas per consumer, address, header or route, on each gateway or shared between them | Available |
| Requests in progress | A [limit by address](plugins/traffic.md#connection-limiting), against the clients that keep many requests open | Available |
| Costs | A [price for each call](plugins/traffic.md#pricing) and for the [tokens of each model](plugins/traffic.md#token-prices), and what each month costs by consumer, service and route, with an export as CSV. A [budget for each API](plugins/traffic.md#cost-budget) or for [each user](plugins/traffic.md#consumer-budget), that warns or refuses the calls once it is spent | Available |
| Response cache | Answers of a service [given again from memory](plugins/traffic.md#response-cache), without mixing the clients | Available |
| Compression | Answers [made smaller](plugins/traffic.md#compression) with gzip, Brotli or Zstandard, as each client accepts | Available |
| CORS | Calls from browsers on another origin | Available |
| Request size | A [largest body](operations.md#largest-request-body) for each API | Available |
| Transformations | Headers and URL parameters added, replaced or removed, and [JSON changed by filters of jq](plugins/transformation.md#data-mapper) | Available |
| Redirects | Clients sent to [another scheme, host or port](plugins/traffic.md#redirect), such as HTTPS | Available |
| Mock responses | A fixed answer in place of an API that does not exist yet | Available |
| HTTPS | Certificates by host, from files or [given to a workspace](admin-api.md#give-a-certificate-to-a-workspace), renewed without restart | Available |
| Automatic certificates (ACME) | Obtained from [Let's Encrypt](admin-api.md#lets-encrypt) and renewed by Soaig | Available |
| Internal certificates (ACME) | Signed by Soaig for the servers of your APIs, which [renew them alone](internal-certificates.md) with nginx, Caddy or Certbot | Available |
| Mutual TLS (mTLS) | A certificate [asked from the clients](operations.md#mutual-tls) of a workspace, or shown to an API | Available |
| Signing key | [Changed while the gateways serve](deployment.md#change-the-signing-key): they learn the new one by themselves | Available |
| Users, roles and audit log | [Who can read or change each workspace](admin-api.md#users-and-roles), and who changed what | Available |
| Self-service | People of the email domains that you choose [create their account and their workspace](admin-api.md#let-people-create-their-own-account). Closed by default | Available |
| Reserved hosts | An administrator [chooses the hosts of a workspace](admin-api.md#reserve-hosts-for-a-workspace), closed to the others | Available |
| Single sign-on | The portal opens with [the accounts of your company](admin-api.md#single-sign-on), over OpenID Connect, with roles by group | Available |
| Second factor | [A code after the password](admin-api.md#two-factor-authentication) in the portal, from an application or by email. Off by default | Available |

## Observability

| Feature | What it does | Status |
| --- | --- | --- |
| Prometheus | Metrics by route and service, with a ready-made Grafana dashboard | Available |
| Access log | JSON on the standard output | Available |
| State of the gateways | In the portal and the [Admin API](admin-api.md) | Available |
| Monitoring | [Problems found](monitoring.md) by the control plane, for Prometheus, by email or for your AI agent over MCP. Off by default | Available |
| Installation of plugins | An administrator installs a plugin, or changes its version, from the [marketplace](marketplace.md). The gateways do not restart | Available |
| Your own plugins | Send [a plugin as a file](marketplace.md#try-your-own-plugin) and choose the workspaces that may use it. A gateway refuses it unless you allow it | Available |
| Status page | A [public page](monitoring.md#publish-a-status-page) for the customers of your APIs: state, availability and incidents. Closed by default | Available |
| Infrastructure map | [Gateways, services and active consumers](portal.md#see-the-whole-platform) on one page of the portal | Available |
| OpenTelemetry | Traces sent to your collector | Available |
| Log shipping | Access log sent in batches to an HTTP address, to [Splunk](splunk.md) or to [Datadog](datadog.md), with every error and only a share of the successes if you want | Available |
| SIEM | Attacks, refused accesses, sign-ins and changes [sent to your security team](siem.md), in the OCSF format | Available |
| Whole exchanges | Requests and responses, bodies included, sent to Fluent Bit | Available |

## AI gateway

| Feature | What it does | Status |
| --- | --- | --- |
| REST to MCP | An API with an OpenAPI document [becomes an MCP server](ai-gateway.md#exposing-an-api-in-one-click) | Available |
| Tools for each consumer | [`tool-acl`](plugins/ai.md#tool-acl) chooses the MCP tools that each consumer sees and calls | Available |
| MCP proxy | Authentication, quotas and logs in front of existing MCP servers | Planned |
| MCP Apps | The answer of a tool opens [as a table or as fields](ai-gateway.md#a-table-instead-of-json) in the conversation | Available |
| Your own MCP Apps | The interfaces that you wrote open in the conversation, with the same checks | Planned |
| LLM gateway | [Model providers](ai-gateway.md#llm-gateway) called with a key that stays in the gateway | Available |
| Sensitive data | [`secret-mask`](plugins/ai.md#secret-mask) masks emails, keys and card numbers before a model receives them | Available |
| Token budgets | An amount of LLM tokens for each consumer, per day or per month, with [its consumption](ai-gateway.md#follow-the-budget-of-each-consumer) | Available |
| Agent guard | Agents that loop, or whose session is too long, are stopped | Available |
| LLM cache | The answer to [the same request](plugins/ai.md#llm-cache) given again, without calling the provider | Available |
| Semantic cache for agents | The final answer of an agent given again when [the same question](plugins/ai.md#semantic-cache) comes back in other words | Available |
| LLM fallback | [Another provider](ai-gateway.md#when-a-provider-fails) when one is down, slow or overloaded | Available |

More in [AI gateway and MCP](ai-gateway.md).
