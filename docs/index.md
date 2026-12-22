---
title: "Soaig: open source API gateway and native AI gateway"
description: "Soaig is a minimalist, open source AI gateway: one door for your APIs, with authentication, quotas and metrics. MCP and LLMs come next."
hide: [navigation, toc]
---

<div class="soaig-hero" markdown>
<div class="soaig-hero__text" markdown>

**So** **AI** **G**ateway
{ .soaig-meaning }

# All your APIs.<br><span class="soaig-glow">One door.</span>

Soaig is the minimalist, native AI gateway. First an API gateway that keeps its promises, then
the same rules for your AI agents.

[Try Soaig](getting-started.md){ .md-button .md-button--primary }
[See the code](https://github.com/soaig-org/soaig-core){ .md-button }

Open source. Version 0.1 to try, not ready for production yet.
{ .soaig-hero__status }

</div>

<!-- diagram: one-door -->

</div>

<div class="soaig-facts" markdown>
<div markdown="span">**1 container** and one file are enough to start</div>
<div markdown="span">**0 database** on the path of a request</div>
<div markdown="span">**100% open source** no paid edition</div>
</div>

<div class="soaig-section" markdown>

## Stop building the same door again

Authentication, quotas, logs: without a gateway, every team writes them again in every service. With Soaig,
you set them once, in front of all of them.

<div class="soaig-compare" markdown>
<div markdown>

**Without a gateway**

<!-- diagram: without -->

</div>
<div markdown>

**With Soaig**

<!-- diagram: with -->

</div>
</div>
</div>

<div class="soaig-section" markdown>

## Nobody gets in without being checked

Each check is a plugin. Turn on the ones you need, for one API or for all of them.
Your code only receives the requests that passed.

<!-- diagram: request -->

[See the plugins](plugins.md){ .soaig-more }

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## A protected API in a few commands

One script starts Soaig with Docker, next to a test API that already has its key, its quota and its
metrics. Then it is your turn: a YAML file in Git, or the Admin API.

[Follow the guide](getting-started.md){ .soaig-more }

</div>
<div markdown>

```bash
git clone https://github.com/soaig-org/soaig-core
cd soaig-core && ./start.sh
curl -H 'X-API-Key: demo-key-do-not-use-in-production' \
  http://localhost:8000/orders/42
```

</div>
</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## The control plane stops. Your APIs keep going.

Each gateway holds its configuration in memory and on disk. It never queries a database to serve a
request, and changes its configuration without dropping the ones in progress.

[Discover the architecture](architecture.md){ .soaig-more }

</div>

<!-- diagram: architecture -->

</div>

<div class="soaig-section" markdown>

## At home among your tools

Soaig speaks open standards. Keep your dashboards, your database and your identity provider: it plugs into them.

<!-- diagram: integrations -->

[Connect your tools](integrations.md){ .soaig-more }

The names belong to their owners, who neither sponsor nor endorse Soaig.
{ .soaig-hub__notice }

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

Coming next
{ .soaig-tag }

## Your APIs, ready for AI agents

Your REST API will become a set of MCP tools, without rewriting it. You will choose what agents can do,
with the keys, rights and quotas you already have.

[See the AI gateway](ai-gateway.md){ .soaig-more }

</div>

<!-- diagram: agent -->

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

Coming with the AI gateway
{ .soaig-tag }

## Your application, inside the conversation

With MCP Apps, an agent does not only answer with text: it opens your interface in the chat. Soaig will
carry it, and each click that calls a tool will pass the same checks as the agent.

[Discover MCP Apps](ai-gateway.md#mcp-apps){ .soaig-more }

</div>

<!-- diagram: app -->

</div>

<div class="soaig-section" markdown>

## Built in the open, one step at a time

A marmoset, not a gorilla: a small core that does its job, and plugins for the rest.

<!-- diagram: roadmap -->

<!-- project-stats -->

</div>

<div class="soaig-final" markdown>

## Open the door

Try it on your machine, tell us what is missing.

[Try Soaig](getting-started.md){ .md-button .md-button--primary }
[:fontawesome-brands-discord: Join us on Discord](https://discord.gg/WNWESv4jex){ .md-button }

</div>
