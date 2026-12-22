---
title: "Roadmap: from API gateway to AI gateway"
description: "The Soaig roadmap: foundations, gateway v0.1, control plane and portal v1.0, then the AI gateway."
---

# Roadmap

Soaig is built in four phases. They come in this order, without announced dates.
The [features](features.md) page says what already works.

<!-- diagram: roadmap -->

| Phase | Version | Content | Status |
| --- | --- | --- | --- |
| 0. Foundations | | Repositories, continuous integration, this site | Done |
| 1. Gateway | v0.1 | Gateway, control plane, Admin API, essential plugins, health checks, shared quotas, plugin template | Done |
| 2. Portal | v1.0 | Since v0.2: admin portal, fleet view, users and roles. To come: WAF, marketplace, Helm chart | In progress |
| 3. AI | after v1.0 | Already there: first LLM gateway, REST to MCP, first MCP App. To come: MCP proxy, your own MCP Apps, LLM fallback, portal assistant | In progress |

## After v1.0

- Kubernetes operator, with the Gateway API.
- Terraform provider.
- External plugin runner, for plugins written in other languages than Lua.

## Follow and influence

Progress is visible in the [soaig-org repositories](https://github.com/soaig-org). An idea or a
need we have missed? [Open an issue](https://github.com/soaig-org/soaig-core/issues)
or tell us on [Discord](https://discord.gg/WNWESv4jex).
