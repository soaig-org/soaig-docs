---
title: "Soaig: the minimalist, native AI gateway"
description: "Soaig is a minimalist, open source AI gateway: your APIs, MCP servers and LLM providers behind one door, with one set of rules."
hide: [navigation, toc]
---

<div class="soaig-hero" markdown>

![Soaig, the marmoset](assets/soaig-logo.svg#only-light){ width="150" height="150" }
![Soaig, the marmoset](assets/soaig-logo-dark.svg#only-dark){ width="150" height="150" }

**So** **AI** **G**ateway
{ .soaig-meaning }

# The minimalist, native AI gateway

Your APIs, MCP servers and LLM providers behind one door, with the same rules for people,
services and agents. Open source.

[Get started](getting-started.md){ .md-button .md-button--primary }
[See the roadmap](roadmap.md){ .md-button }

</div>

<!-- project-stats -->

!!! info "The API gateway first, AI next"
    Soaig is in early development and no version has been released yet. It starts with an API gateway
    that keeps its promises. The MCP and LLM features come after it, see the [roadmap](roadmap.md).

<div class="soaig-flow" markdown>
<div class="soaig-flow__box" markdown>
**Clients**
Applications, partners, AI agents
</div>
<div class="soaig-flow__arrow" aria-hidden="true">→</div>
<div class="soaig-flow__box soaig-flow__box--gateway" markdown>
**Soaig**
Authentication, quotas, routing, logs
</div>
<div class="soaig-flow__arrow" aria-hidden="true">→</div>
<div class="soaig-flow__box" markdown>
**Your services**
REST APIs, MCP servers, LLM providers
</div>
</div>

<div class="grid cards" markdown>

-   **Native**

    MCP and LLMs will be handled by the gateway itself, with the authentication, quotas and logs of
    your APIs.

    [AI gateway and MCP](ai-gateway.md)

-   **Minimalist**

    A marmoset, not a gorilla. One container and one file are enough to start. The rest is a
    plugin you choose to enable.

    [Architecture](architecture.md)

-   **Open source**

    Gateway, control plane, portal and official plugins under Apache 2.0. No feature kept for a
    paid edition.

    [Contributing](contributing.md)

</div>
