---
title: "MCP and LLM gateway for AI agents (planned)"
description: "Planned after v1.0: expose your REST APIs to AI agents over MCP, govern existing MCP servers and control the use of LLM providers with Soaig."
---

# AI gateway and MCP

!!! note "Phase 3 of the [roadmap](roadmap.md)"
    This page describes the design. Details may change before it is released.

The AI gateway is not a separate product. It is a family of plugins of the same gateway, so the
authentication, quotas and logs you already have also apply to agents.

## Three ways to serve MCP

<!-- diagram: mcp -->

| Mode | What it does | Use it to |
| --- | --- | --- |
| Convert | Builds MCP tools from the OpenAPI document of a service, and turns each tool call into a REST request | Open an existing API to agents |
| Aggregate | Groups the tools of several services behind one address | Offer a catalog per team or product |
| Proxy | Forwards to an existing MCP server and adds your policies | Govern third-party MCP servers |

## Exposing an API in one click

1. In the portal, open a service that has an OpenAPI document and choose to expose it over MCP.
2. Each operation becomes a tool. Only read operations are enabled by default. Those that write or
   delete are listed, but you have to enable them.
3. Check the list of tools as an agent will see it, and try one.
4. Copy the address into your MCP client.

The same action exists in the Admin API, so it can be automated.

## Access control for each tool

Soaig decides who can call which tool, by consumer or by group. The descriptions of third-party tools
are pinned: a change that nobody approved is not passed on to agents.

## MCP Apps

[MCP Apps](https://modelcontextprotocol.io/seps/1865-mcp-apps-interactive-user-interfaces-for-mcp) is an official
extension of MCP. A tool can come with an interface, a small web page that the chat application opens in a
sandbox, inside the conversation. The user picks a date, fills in a form or reads a chart without leaving it.

<!-- diagram: app -->

What Soaig will do:

- **Carry the interfaces**: the `ui://` resources of your MCP servers will reach the applications that support them.
- **Check each action**: a click that calls a tool will go through the same key, rights and quota as a call of the
  agent.

An application that does not support MCP Apps still receives the text answer of the tool.

## LLM gateway

<!-- diagram: llm -->

One address in front of several model providers. Your applications use a Soaig token, and the keys of
the providers never leave the gateway.

- **Routing**: weights between models, fallback to another provider after an error or a limit.
- **Budgets**: a cap in tokens or in amount per consumer, group or model, with an alert before the cap.
- **Tracking**: cost, tokens, latency and errors, by consumer and by model.
