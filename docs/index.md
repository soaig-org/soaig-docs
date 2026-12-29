---
title: "Soaig: open source API gateway, AI gateway and WAF"
description: "Stop stacking a WAF, an API manager and an LLM gateway: Soaig brings them together in one tool, free and open source."
hide: [navigation, toc]
---

<div class="soaig-hero" markdown>
<div class="soaig-hero__text" markdown>

**So** **AI** **G**ateway
{ .soaig-meaning }

# Stop stacking tools.<br><span class="soaig-glow">One is enough.</span>

A WAF, an API manager, an LLM gateway: with Soaig, all of it is there, **for free, in one single tool**.

[Try Soaig](getting-started.md){ .md-button .md-button--primary }
[Open the live demo](https://demo.soaig.org/){ .md-button }

[Open source](https://github.com/soaig-org/soaig-core). Version 0.10 to try, not ready for production before 1.0.
{ .soaig-hero__status }

</div>

<!-- diagram: one-tool -->

</div>

<div class="soaig-facts" markdown>
<div markdown="span">**[60,000 requests/s](#performance)** on a single CPU</div>
<div markdown="span">**[A marketplace](#marketplace)** of signed plugins</div>
<div markdown="span">**[100% open source](#open-source)** no paid edition</div>
</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

3A gateway: API, APP, AI
{ .soaig-tag }

## All your APIs. One door.

Soaig is the minimalist **API Gateway + APP Gateway + AI Gateway + WAF**. First an API gateway that keeps its promises, with a web
application firewall inside, then the same rules for your AI agents.

[See the features](features.md){ .soaig-more }

</div>

<!-- diagram: one-door -->

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## Fast, on a single CPU { #performance }

Soaig serves about 60,000 requests per second on one CPU, and more than 130,000 on four. HTTPS only costs 7 to 8% of them, when the
connections stay open.

Measured on a Mac mini M5 Pro, with tiny responses and no plugin. Your server will give other numbers: the commands to run the test
again are published.

[See all the measurements](performance.md){ .soaig-more } · [Size your infrastructure](sizing.md){ .soaig-more }

</div>

<!-- diagram: throughput -->

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## A marketplace of plugins { #marketplace }

Choose a plugin in the portal: it is installed on all your gateways, without a restart and without building an image. Each package is
signed, and each gateway checks its signature.

The catalog has the official plugins. It opens to the community with v1.0.

[Discover the marketplace](marketplace.md){ .soaig-more } · [See the plugins](plugins.md){ .soaig-more }

</div>

<!-- screenshot: marketplace | The marketplace in the portal: the plugins available, their version and the button to install them -->

</div>

<div class="soaig-section" markdown>

## 100% open source { #open-source }

The portal, the web application firewall, single sign-on, the AI plugins: everything is there, under the Apache 2.0 license. There is no
paid edition, and no reserved feature.

<!-- diagram: repositories -->

[Take part in the project](https://github.com/soaig-org/.github/blob/main/CONTRIBUTING.md){ .soaig-more }

</div>

<div class="soaig-section" markdown>

## A web application firewall, inside

SQL injections, scripts, path traversal: with the rules of OWASP and an engine in Rust, the gateway stops the attacks before they reach
your APIs. Start by detecting, read what it finds in the portal, then block.

<!-- screenshot: attacks | The attacks on an API: the rules that match the most, and the last suspicious requests -->

[Discover the WAF](waf.md){ .soaig-more }

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

Security by design
{ .soaig-tag }

## Encryption comes first

Between the gateways and the control plane, encryption is always on: TLS 1.3, a certificate on both sides, a signed configuration. In
front of your APIs, the old ciphers are refused.

The exchange of the keys is already made to resist quantum computers, with recent clients.

[See how Soaig is protected](security.md){ .soaig-more }

</div>

<!-- diagram: encryption -->

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## Solid, because it is broken on purpose

Before each release, a test breaks two gateways and everything around them, in a random order. Meanwhile, clients check every answer. The
version is only published if they see what is expected.

Every night, Soaig also serves an hour of traffic while its configuration keeps changing. One lost request, or a memory that grows, and
the test fails.

[See the measurements](performance.md#endurance){ .soaig-more }

</div>

<!-- diagram: faults -->

</div>

<div class="soaig-facts" markdown>
<div markdown="span">**Over 97%** of the Go and Lua code is run by the tests</div>
<div markdown="span">**[The big choices explained](https://github.com/soaig-org/soaig-core/tree/main/docs/adr)** in public, with their reasons</div>
<div markdown="span">**[Limits written down](security.md#known-limits)** and not ready for production before 1.0</div>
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

[Why Soaig, for a CIO and for a developer](why.md){ .soaig-more }

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## Small on purpose

Soaig keeps its core small: routes, load balancing, HTTPS. The rest is a plugin, off until you turn it on, for one API or for
a whole workspace. What you do not use does not run on your requests.

The gateway and the control plane are about 55 MB to download, together.

[Why Soaig stays light](architecture.md#small-on-purpose){ .soaig-more }

</div>

<!-- diagram: minimal -->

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

## A firewall 4 to 11 times faster

The WAF finds the attacks of the OWASP rules and refuses them. On one CPU, its new engine, in Rust, serves 4 to 11
times more requests than the previous one. It still costs a large part of the throughput: turn it on where you need it.

An address that insists can be banned, on the advice of AbuseIPDB if you choose so.

[See the measurements](performance.md#the-impact-of-the-waf){ .soaig-more } · [See the bans](plugins/security.md#ban){ .soaig-more }

</div>

<!-- diagram: waf-engine -->

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## A protected API in a few commands

One file starts Soaig with Docker, and a link creates your account. Then three answers in the portal publish your API,
with its key.

[Follow the guide](getting-started.md){ .soaig-more }

</div>
<div markdown>

```bash
curl -fsSLO https://soaig.org/compose.yaml
docker compose up --detach --wait
docker compose exec control-plane soaig-control-plane admin-link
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

## Your tools, if you want them

Soaig works alone. Each integration is optional: connect your dashboards, your logs or your identity provider the day you need them.

<!-- diagram: integrations -->

[Connect your tools](integrations.md){ .soaig-more }

The names belong to their owners, who neither sponsor nor endorse Soaig.
{ .soaig-hub__notice }

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

AI gateway
{ .soaig-tag }

## Your APIs, ready for AI agents

Your REST API becomes a set of MCP tools, without rewriting it. You choose what agents can do,
with the keys, rights and quotas you already have.

[See the AI gateway](ai-gateway.md){ .soaig-more }

</div>

<!-- diagram: agent -->

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

MCP Apps
{ .soaig-tag }

## Your application, inside the conversation

With MCP Apps, an agent does not only answer with text. Today, Soaig shows the answer of your API as a table or as
fields, inside the chat. Next, it will open the interfaces that you wrote.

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
