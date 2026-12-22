---
title: "LLM and MCP gateway for AI agents"
description: "Call LLM providers through Soaig, with a budget of tokens for each consumer. Next: expose your REST APIs to AI agents over MCP."
---

# AI gateway and MCP

!!! note "What works today"
    The [LLM gateway](#llm-gateway) is available. The parts about MCP describe the design, see the
    [roadmap](roadmap.md): details may change before they are released.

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

One address in front of your model providers. Your applications use a Soaig key, and the keys of the providers never
leave the gateway. Three [plugins](plugins.md#ai), available today, do the work:

- **[`llm-proxy`](plugins.md#llm-proxy)** calls the provider with its key and counts the tokens, streams included.
- **[`token-budget`](plugins.md#token-budget)** gives each consumer an amount of tokens per day or per month.
- **[`agent-guard`](plugins.md#agent-guard)** stops an agent that loops, or whose session is too long.

### Your first model behind Soaig

1. Write the key of the provider in a file of the gateway, `/etc/soaig/secrets/default/openai`, and set
   `SOAIG_SECRETS_DIR=/etc/soaig/secrets`. `default` is the name of the workspace. The key is never part of the
   configuration, and you change it without restarting.
2. Describe the provider as a service, with its plugins:

```yaml
format: soaig/v1

services:
  - name: openai
    protocol: https
    host: api.openai.com
    path: /v1
    read_timeout: 600000 # a model may think for minutes

routes:
  - name: openai
    service: openai
    paths: [/openai]

plugins:
  - name: clients
    plugin: key-auth
    service: openai
    config:
      header_names: [Authorization, X-API-Key]
  - name: openai
    plugin: llm-proxy
    service: openai
    config:
      format: openai
      secret: openai
  - name: budget
    plugin: token-budget
    service: openai
    config:
      budgets:
        - { window: month, tokens: 5000000 }
```

3. Add a consumer with an API key, as in [Getting started](getting-started.md).
4. Keep the SDK of the provider, and change two settings:

```python
client = OpenAI(base_url="https://gateway.example.com/openai", api_key=SOAIG_KEY)
```

When the budget is used up, the next call gets a 429 and the SDKs of OpenAI and Anthropic stop trying. A call that has
started is never cut, so the last one can go past the budget.

### Providers

The format does not change: Soaig does not translate from one provider to another.

| Provider | `format` | `host` and `path` of the service |
| --- | --- | --- |
| OpenAI | `openai` | `api.openai.com`, `/v1` |
| Anthropic | `anthropic` | `api.anthropic.com`, without `path` |
| Google Gemini | `openai` | `generativelanguage.googleapis.com`, `/v1beta/openai` |
| Mistral | `openai` | `api.mistral.ai`, `/v1`, with `stream_usage: false` |
| Azure OpenAI | `openai` | `<resource>.openai.azure.com`, `/openai/v1` |
| Ollama, on your own machine | `openai` | Its address with the port 11434 and the protocol `http`, `/v1`, without `secret` |
| Another server compatible with OpenAI | `openai` | Its address |

These settings come from the documentation of each provider. The automatic tests use a false provider. Among the
real ones, only Ollama was tried, by hand.

!!! tip "With Ollama"
    Leave `stream_usage` on, or the tokens of the streams are not counted. When Ollama only listens on `127.0.0.1`, it
    answers 403 to the names that it does not know: use an IP address, `localhost`, or `host.docker.internal` from
    Docker Desktop.

### Following the tokens

[Prometheus](plugins.md#prometheus) counts the tokens by route and model, and measures the time before the first
answer. [OpenTelemetry](plugins.md#opentelemetry) adds them to the traces, and the [logs](plugins.md#http-log) hold
them for each call. Prompts and answers are not stored by these three plugins.

### Coming next

Fallback to another provider after an error or a limit, and rules on the tools that an agent may call.
