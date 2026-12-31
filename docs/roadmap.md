---
title: "Roadmap: from API gateway to AI gateway"
description: "The Soaig roadmap: API gateway, admin portal, AI gateway, WAF, marketplace, certificates and integrations are here. Version 1.0 comes next."
---

# Roadmap

Soaig is built step by step, in this order. No date is announced: a step is released when it works.
The [features](features.md) page says what already works, and the [changelog](changelog.md) what each version brought.

<!-- diagram: roadmap -->

| Step | Version | Content | Status |
| --- | --- | --- | --- |
| 1. Gateway | v0.1 | Gateway, control plane, Admin API, essential plugins, health checks, shared quotas, plugin template | Done |
| 2. Portal | v0.2 | Admin portal, fleet view, users and roles, audit log, Helm chart | Done |
| 3. AI gateway | v0.3 | [LLM gateway](ai-gateway.md#llm-gateway), [REST to MCP](ai-gateway.md#exposing-an-api-in-one-click), first [MCP App](ai-gateway.md#mcp-apps). Also clusters of gateways and single sign-on | Done |
| 4. WAF | v0.4 | [Attacks detected, then blocked](plugins/security.md#waf), before they reach your APIs. Also [gRPC services](operations.md#grpc-services) and [hosts reserved for a workspace](admin-api.md#reserve-hosts-for-a-workspace) | Done |
| 5. Protection and costs | v0.5 | A [faster WAF](performance.md#the-impact-of-the-waf), [bans](plugins/security.md#ban), [countries](plugins/security.md#geoip), [caches](plugins/traffic.md#response-cache), [a price for each call](plugins/traffic.md#pricing), and the [plugins of each workspace](admin-api.md#choose-the-plugins-of-a-workspace) | Done |
| 6. Marketplace | v0.6 | Plugins [installed from the portal](marketplace.md) on every gateway. Also the mode [under attack](plugins/security.md#under-attack), the [status page](monitoring.md#publish-a-status-page), and [chaos tests](https://github.com/soaig-org/soaig-core/tree/main/tests/chaos) before each version | Done |
| 7. Teams and budgets | v0.7 | A [budget for each API](plugins/traffic.md#cost-budget), a [manager for each workspace](portal.md#choose-who-to-contact), the [rights of a user](portal.md#users-and-roles) in one tab, and a new light theme for the portal | Done |
| 8. Certificates and Kubernetes | v0.8 | [Certificates for each workspace](admin-api.md#give-a-certificate-to-a-workspace), requested from Let's Encrypt and renewed by Soaig, and the [`Ingress` objects](kubernetes-ingress.md) of Kubernetes. Also the [sign-up of your teams](admin-api.md#let-people-create-their-own-account) and [WAF rules with conditions](plugins/security.md#combine-several-conditions) | Done |
| 9. Integrations | v0.9 | [OpenID Connect for your APIs](plugins/access.md#oidc), security events sent to [a SIEM](siem.md), logs sent to [Splunk](splunk.md) and [Datadog](datadog.md). A [simpler installation](getting-started.md), a [second factor](admin-api.md#two-factor-authentication) for the portal, and [your own plugins](marketplace.md#try-your-own-plugin). For the AI, a [price for the tokens](plugins/traffic.md#token-prices) with a monthly budget for each user, and a [semantic cache](plugins/ai.md#semantic-cache) for agents | Done |
| 10. Keys and HTTPS | v0.10 | A [signing key](deployment.md#change-the-signing-key) that you change while the gateways serve, [redirects](plugins/traffic.md#redirect) to HTTPS, and [routes for HTTPS only](configuration.md#which-route-takes-a-request) | Done |
| 11. Trust | v0.11 | [Mutual TLS](operations.md#mutual-tls), for your clients and for your services. Requests [checked against your OpenAPI document](plugins/security.md#request-validator), and [webhooks](plugins/access.md#webhook-signature) against their signature. For the AI, the [tools of each consumer](plugins/ai.md#tool-acl) and [sensitive data masked](plugins/ai.md#secret-mask). On Kubernetes, a first version of the [Gateway API](kubernetes-ingress.md#gateway-api) | Done |
| 12. Lighter | v0.12 | An image with the [essential plugins](marketplace.md) only, the others installed when you need them. [Client certificates](operations.md#mutual-tls) signed and revoked by Soaig, and [two workspaces compared](portal.md#compare-two-workspaces) | Done |
| 13. Version 1.0 | v1.0 | Soaig ready for production. Traffic split, and the marketplace open to the plugins of the community | Next |

**Soaig is not ready for production before version 1.0**. The versions until then are there to try it.

## Also planned

- Calls to functions hosted elsewhere, such as AWS Lambda, signed by the gateway. Then small functions in WebAssembly.

## The AI gateway goes on

- MCP proxy, in front of the MCP servers that you already have.
- Your own interfaces in MCP Apps.
- An assistant in the portal.

## After v1.0

- Kubernetes operator.
- Terraform provider.
- External plugin runner, for plugins written in other languages than Lua.

## Follow and influence

Progress is visible in the [soaig-org repositories](https://github.com/soaig-org). An idea or a
need we have missed? [Open an issue](https://github.com/soaig-org/soaig-core/issues)
or tell us on [Discord](https://discord.gg/WNWESv4jex).
