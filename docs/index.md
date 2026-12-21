---
title: "Soaig: the open source API gateway that speaks MCP"
description: "Soaig is an open source API gateway built on NGINX and Lua. Manage your APIs, expose them to AI agents over MCP, keep control of both."
hide: [navigation, toc]
---

<div class="soaig-hero" markdown>

![Soaig, the marmoset](assets/soaig-logo.svg#only-light){ width="150" height="150" }
![Soaig, the marmoset](assets/soaig-logo-dark.svg#only-dark){ width="150" height="150" }

**So** **AI** **G**ateway
{ .soaig-meaning }

# The open source API gateway that speaks MCP

Manage your APIs. Open them to AI agents. Keep control of both, with one set of policies
for people, services and agents.

[Get started](getting-started.md){ .md-button .md-button--primary }
[See the roadmap](roadmap.md){ .md-button }

</div>

<!-- project-stats -->

!!! info "Soaig is in early development"
    No version has been released yet. This site describes what is being built, and each page
    says in which phase a feature arrives. The [roadmap](roadmap.md) is public, and now is
    the best time to weigh in.

## One door for every client

Your APIs already have authentication, quotas and logs. AI agents should go through the same
door, not around it.

<div class="soaig-flow" markdown>
<div class="soaig-flow__box" markdown>
**Clients**
Applications, partners, AI agents
</div>
<div class="soaig-flow__arrow" aria-hidden="true">→</div>
<div class="soaig-flow__box soaig-flow__box--gateway" markdown>
**Soaig**
Authentication, quotas, routing, transformation, logs, REST to MCP
</div>
<div class="soaig-flow__arrow" aria-hidden="true">→</div>
<div class="soaig-flow__box" markdown>
**Your services**
REST APIs, MCP servers, LLM providers
</div>
</div>

## Why Soaig

<div class="grid cards" markdown>

-   :material-feather:{ .lg .middle } **Small on the request path**

    ---

    A marmoset, not a gorilla. A request only needs lookups in memory: no database, no call
    to the control plane.

    [Architecture](architecture.md)

-   :material-robot-outline:{ .lg .middle } **Ready for AI agents**

    ---

    Turn a REST API into an MCP server from its OpenAPI document, with access rules for each
    tool.

    [AI gateway and MCP](ai-gateway.md)

-   :material-puzzle-outline:{ .lg .middle } **Extensible in Lua**

    ---

    Every policy is a plugin, with the same life cycle as those you write yourself.

    [Plugins](plugins.md)

-   :material-heart-pulse:{ .lg .middle } **Stable first**

    ---

    The release process requires a 24-hour endurance test before each version, with its report
    published here.

    [Performance and stability](performance.md)

-   :material-api:{ .lg .middle } **API first**

    ---

    Whatever the admin portal does goes through a documented REST API, open to your scripts
    and to Git.

    [Features](features.md)

-   :material-source-branch:{ .lg .middle } **Open source, all of it**

    ---

    Gateway, control plane, portal and official plugins under Apache 2.0. No feature kept for
    a paid edition.

    [Contributing](contributing.md)

</div>
