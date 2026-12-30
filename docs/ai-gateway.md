---
title: "LLM and MCP gateway for AI agents"
description: "Call LLM providers through Soaig, with a budget of tokens for each consumer. Expose your REST APIs to AI agents over MCP."
---

# AI gateway and MCP

!!! note "What works today"
    The [LLM gateway](#llm-gateway) and the [conversion of a REST API to MCP](#exposing-an-api-in-one-click), with
    [an interface for its answers](#a-table-instead-of-json), are available. The parts marked as planned describe the
    design, see the [roadmap](roadmap.md): details may change before they are released.

The AI gateway is not a separate product. It is a family of plugins of the same gateway, so the
authentication, quotas and logs you already have also apply to agents.

## Three ways to serve MCP

<!-- diagram: mcp -->

| Mode | What it does | Use it to | Status |
| --- | --- | --- | --- |
| Convert | Builds MCP tools from the OpenAPI document of a service, and turns each tool call into a REST request | Open an existing API to agents | Available |
| Aggregate | Groups the tools of several services behind one address | Offer a catalog per team or product | Planned |
| Proxy | Forwards to an existing MCP server and adds your policies | Govern third-party MCP servers | Planned |

## Exposing an API in one click

1. In the portal, open a service and choose **Expose as MCP**.
2. Give its OpenAPI 3 document. Each operation becomes a tool. Only the operations that read are selected. Those that
   write or delete are listed, but you have to choose them.
3. Copy the configuration that the page shows into your agent:

```json
{
  "mcpServers": {
    "orders": {
      "type": "http",
      "url": "https://gateway.example.com/orders/mcp",
      "headers": { "X-API-Key": "YOUR_KEY" }
    }
  }
}
```

Agents connect to `/mcp` under the path of the route. Soaig turns each call of a tool into a request to your API, on
the same route: the key, the quotas and the logs apply, and a tool never reaches what its client could not call
directly.

!!! warning "Ask for a key first"
    A route without [authentication](plugins/access.md) is open to every agent that reaches the gateway. The portal
    warns you.

### The same from Git

`soaigctl tools orders openapi.yaml` writes the plugin [`mcp`](plugins/ai.md#mcp) of the service `orders`, ready for your
declarative file. A tool needs little:

```yaml
format: soaig/v1

services:
  - name: orders
    host: orders.internal
    port: 8080

routes:
  - name: orders
    service: orders
    paths: [/orders]

plugins:
  - name: clients
    plugin: key-auth
    service: orders
  - name: orders-mcp
    plugin: mcp
    service: orders
    config:
      tools:
        - name: getOrder
          description: Reads an order, with its lines and its delivery.
          path: /orders/{id}
          input_schema:
            type: object
            required: [id]
            properties:
              id: { type: string }
```

The model chooses its tools with their descriptions: read them again, and say when to use each tool.

### Agents that can connect

Soaig accepts the versions `2026-07-28`, `2025-11-25` and `2025-06-18` of MCP, over HTTP. The agent must be able to send
a key in a header, or sign people in with OAuth at your identity provider. A route can also ask for nothing, for data that
anyone may read.

[Connect ChatGPT, Claude and Gemini](connect-ai-apps.md) says what each application accepts, with the steps.

## Access control for each tool

Today, a client may call every enabled tool of the route. To offer other tools to another group, create a second route
with its own `mcp` and [`acl`](plugins/access.md#acl) plugins.

Planned: rights for each tool, by consumer or by group. The descriptions of third-party tools will be pinned: a change
that nobody approved will not be passed on to agents.

## MCP Apps

[MCP Apps](https://modelcontextprotocol.io/seps/1865-mcp-apps-interactive-user-interfaces-for-mcp) is an official
extension of MCP. A tool can come with an interface, a small web page that the chat application opens in a
sandbox, inside the conversation.

### A table instead of JSON

Soaig provides a first interface, for the APIs that have none. In the page **Expose as MCP** of the portal, choose it for
a tool. In a declarative file, it is one line, `view: data`:

```yaml
tools:
  - name: listOrders
    description: Lists the orders, the most recent first.
    path: /orders
    view: data
```

The chat application then shows a list as a table that the user can sort, and an object as its fields. The page follows
the theme of the application, loads nothing from elsewhere, and only reads: it changes nothing in your API.

### Your own interfaces

Planned: the user picks a date, fills in a form or reads a chart without leaving the conversation.

<!-- diagram: app -->

- **Your page on your tool**: you will attach an interface to a tool of your API.
- **Carry the interfaces**: the `ui://` resources of your MCP servers will reach the applications that support them.
- **Check each action**: a click that calls a tool will go through the same key, rights and quota as a call of the
  agent.

An application that does not support MCP Apps still receives the text answer of the tool.

## LLM gateway

<!-- diagram: llm -->

One address in front of your model providers. Your applications use a Soaig key, and the keys of the providers never
leave the gateway. Six [plugins](plugins/ai.md), available today, do the work:

- **[`llm-proxy`](plugins/ai.md#llm-proxy)** calls the provider with its key and counts the tokens, streams included.
- **[`token-budget`](plugins/ai.md#token-budget)** gives each consumer an amount of tokens per day or per month.
- **[`llm-cache`](plugins/ai.md#llm-cache)** gives again the answer to the same request, without paying for it twice.
- **[`semantic-cache`](plugins/ai.md#semantic-cache)** gives an agent the answer to a question already asked in other words.
- **[`agent-guard`](plugins/ai.md#agent-guard)** stops an agent that loops, or whose session is too long.
- **[`secret-mask`](plugins/ai.md#secret-mask)** masks emails, keys and card numbers before a model receives them.

### Your first model behind Soaig

1. Write the key of each provider in a file of the gateway, such as `/etc/soaig/secrets/default/openai`, and set
   `SOAIG_SECRETS_DIR=/etc/soaig/secrets`. `default` is the name of the workspace. The key is never part of the
   configuration, and you change it without restarting.
2. Name your providers, in the order to try them, and a path. The budget is optional:

```yaml
format: soaig/v1

plugins:
  - name: llm
    plugin: llm-proxy
    paths: [/llm]
    config:
      providers:
        - provider: openai
          models: { fast: a-model-of-openai }
        - provider: mistral
          models: { fast: a-model-of-mistral }
  - name: budget
    plugin: token-budget
    route: llm
    config:
      budgets:
        - { window: month, tokens: 5000000 }
```

3. Add a consumer with an API key, as in [Quick start](getting-started.md).
4. Keep the SDK of the provider, and change two settings:

```python
client = OpenAI(base_url="https://gateway.example.com/llm", api_key=SOAIG_KEY)
```

When the budget is used up, the next call gets a 429 and the SDKs of OpenAI and Anthropic stop trying. A call that has
started is never cut, so the last one can go past the budget.

### What Soaig creates for you

Until version 0.4.0, a provider needed a service, a route and its authentication. From version 0.5.0, the plugin brings
them, and they follow it: turned off, its paths answer 503, and deleted, nothing remains.

- **The addresses.** Soaig knows `openai`, `anthropic`, `mistral`, `gemini` and `ollama`. For another server or another
  address, create a service and give its name as `provider`. A service named `openai` replaces the known one.
- **The order.** The first provider of the list that has the model answers, and the next one takes over
  [when it fails](#when-a-provider-fails). With several providers, `models` says which one has which model.
- **The key of the clients.** Nobody calls without a Soaig key. To choose its options, write your own
  [`key-auth`](plugins/access.md#key-auth) with `route: llm`. With `enabled: false`, the paths are open to all. A
  [`jwt`](plugins/access.md#jwt) on this route or on everything replaces the keys.
- **The other plugins.** The route has the name of the plugin: give `route: llm` to a quota or a budget.
- **Both formats.** The SDK of Anthropic uses the same address, and reaches `anthropic` or `ollama`.

In the portal, choose `llm-proxy` in the plugins, a path and your providers. The page then shows what was created, and names
the files of keys that a gateway does not find.

### On a service of your own

The plugin also works on a service that you write. Use it for a server of your own, or for settings that differ from one
consumer to another:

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
```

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

### When a provider fails

The next provider of the list `providers` that has the model answers. Each one is a provider that Soaig knows, or a service, which
needs no route. Here, a service named `openai` only shortens the wait before `mistral` is tried:

```yaml
services:
  - { name: openai, protocol: https, host: api.openai.com, path: /v1, read_timeout: 60000 }

plugins:
  - name: openai
    plugin: llm-proxy
    paths: [/openai]
    config:
      providers:
        - provider: openai
          models: { fast: a-model-of-openai }
        - provider: mistral
          models: { fast: a-model-of-mistral }
```

Soaig calls the next provider when the one before cannot be reached, is too slow, refuses the key of the gateway, or answers
that it is overloaded. Your application changes nothing.

- **One format.** A provider that speaks the format of OpenAI is replaced by another one that speaks it, and the same for
  Anthropic.
- **Models.** `models` gives the model to use in place of the one that the client asked for. A model that is not in this list
  is not tried there.
- **Before the answer only.** Once an answer has begun, a failure cuts it.
- **Waiting time.** A provider that stays silent makes each request wait for its `read_timeout`: lower it if your models answer
  fast.
- **Your data.** Prompts go to each provider that is tried. Only list the ones that may receive them.

The [page of the plugin](https://github.com/soaig-org/soaig-marketplace/blob/main/plugins/llm-proxy/README.md#when-a-provider-fails)
gives the calls that stay with the first provider, such as embeddings. This was tried with false providers only.

!!! warning "The setting `fallbacks` is deprecated"
    On a service, `fallbacks` lists the other providers. It keeps working until version 1.0, which removes it: use `providers`
    in its place.

### Follow the budget of each consumer

From version 0.5.0, the page [**Token budgets**](portal.md#follow-the-token-budgets) of the portal shows what each consumer
used and what is left. The Admin API gives the same, for all the gateways together:

```bash
curl -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  "http://localhost:8001/v1/token-budgets?workspace=default&consumer=ann"
```

```json
{"items": [{"workspace": "default", "consumer": "ann", "plugin_id": "…", "window": "month", "limit": 5000000, "used": 1250000,
  "remaining": 3750000, "resets_at": "2027-02-01T00:00:00Z", "shared": true, "last_used_at": "2027-01-14T09:12:40Z"}]}
```

A consumer reads its own budgets with its key, at `/token-budget` under the path of the route. This call uses no token, and works
when nothing is left:

```bash
curl -H "Authorization: Bearer $SOAIG_KEY" https://gateway.example.com/llm/token-budget
```

- Give each user a consumer and a key: each one then has a budget and a consumption.
- To limit what each user spends instead of its tokens, give [prices to your models](plugins/traffic.md#consumer-budget).
- The list comes with the [reports of the gateways](settings.md), every 5 seconds by default, and shows the current day and month only.
- A consumer appears after its first call of the day or of the month.
- With several gateways, set `shared: true` in the plugin: they [count together](operations.md#quotas-shared-between-gateways).
  Otherwise each one counts alone, and a consumer can go past its limit.

### Following the tokens

[Prometheus](plugins/observability.md#prometheus) counts the tokens by route and model, and measures the time before the first
answer. [OpenTelemetry](plugins/observability.md#opentelemetry) adds them to the traces, and the [logs](plugins/observability.md#http-log) hold
them for each call. Prompts and answers are not stored by these three plugins.

### Coming next

Rules on the tools that an agent may call.
