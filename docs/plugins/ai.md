---
title: "AI plugins: MCP, LLM providers, tokens"
description: "Open your APIs to AI agents over MCP, call LLM providers with a key that stays in the gateway, and set token budgets."
---

# AI plugins

`mcp` opens your APIs to AI agents, and `tool-acl` chooses the tools of each one. The others work together, in front of a model:
[AI gateway](../ai-gateway.md#llm-gateway) shows a complete example. None of them applies to a whole workspace.

## mcp

<!-- plugin: mcp -->

You do not have to write its settings: the portal and `soaigctl tools` make them from an OpenAPI document, see
[AI gateway](../ai-gateway.md#exposing-an-api-in-one-click).

```yaml
plugins:
  - name: orders-tools
    plugin: mcp
    service: orders
    config:
      tools:
        - name: get_order
          description: Reads an order from its number.
          path: /orders/{id}
          input_schema:
            type: object
            required: [id]
            properties:
              id: { type: integer }
```

<!-- settings: mcp -->

`view: data` shows the answer of a tool [as a table or as fields](../ai-gateway.md#a-table-instead-of-json).
[Prometheus](observability.md#prometheus) counts the calls of each tool. Add [`jwt`](access.md#jwt) or
[`key-auth`](access.md#key-auth): without them, the tools are open to every agent that reaches the gateway.

## tool-acl

<!-- plugin: tool-acl -->

It needs `mcp` on the same route or service, and a plugin that tells who the client is, such as [`key-auth`](access.md#key-auth).
It is not in the image of the gateway: [install it from the marketplace](../marketplace.md), with version 0.10.0 or a newer one.

```yaml
plugins:
  - name: orders-rights
    plugin: tool-acl
    route: orders-tools
    config:
      everyone: [get_status]
      rules:
        - { groups: [support], tools: ["get_*", create_order] }
        - { consumers: [back-office], tools: ["*"] }
```

<!-- settings: tool-acl -->

Here the consumers of the group `support` read and create orders, `back-office` has every tool, and the others only `get_status`.

- A tool that no rule gives is hidden and refused, as if it did not exist. A new tool stays closed until you open it.
- **The route then only serves the agents**, and refuses the direct calls to the API with a 403. Otherwise, a client could go around
  the rules with the same key. For the clients that call the API directly, add another route to the service, with
  [`acl`](access.md#acl) if needed.
- The logs name the tool that was refused, in `refused_tool`.

## secret-mask

<!-- plugin: secret-mask -->

Your clients keep writing as before, and the provider reads `[EMAIL_1]` where they wrote an address. The plugin is not in the image
of the gateway: [install it from the marketplace](../marketplace.md), with version 0.10.0 or a newer one.

```yaml
plugins:
  - name: llm-mask
    plugin: secret-mask
    route: llm
```

<!-- settings: secret-mask -->

| Sent by the client | Received by the model |
| --- | --- |
| `Refund bob@example.com on 4111 1111 1111 1111` | `Refund [EMAIL_1] on [CARD_1]` |

- It reads the whole body: messages, instructions, tools and their results. A value keeps the same name in the whole request, so the
  model can tell two people apart.
- It runs before `llm-proxy`: the providers that take over and the caches only see the names too.
- **The answer keeps the names.** An agent that needs the real address to call a tool does not have it.
- **It does not recognize everything.** A password alone, a person's name, a phone number, the secret key of AWS or the text of an
  image goes through.
- The logs count the masked values by type, in `masked`, and never show them.

| Answer | Reason |
| --- | --- |
| 400 `bad_request` | The plugin cannot read the request: its body is not JSON or is compressed, or it opens a WebSocket |
| 413 `request_too_large` | The body is too large |

## llm-proxy

<!-- plugin: llm-proxy -->

Your applications use a Soaig key, and never see the one of the provider. They keep the SDK of the provider: only the address
and the key change. The settings of each provider are in [AI gateway](../ai-gateway.md#providers).

```yaml
plugins:
  - name: openai
    plugin: llm-proxy
    service: openai
    config:
      format: openai
      secret: openai
      aliases: { fast: the-name-of-a-model }
```

<!-- settings: llm-proxy -->

With `paths`, the plugin needs no service and no route, and only takes `providers`: the [list of the
providers](../ai-gateway.md#what-soaig-creates-for-you), in the order to try them. On a service, it takes the other settings. `fallbacks` is
[deprecated](../ai-gateway.md#when-a-provider-fails): use `providers` in its place.

Only the calls whose tokens can be counted pass. The key would also open the files and the batches of your account: those are
refused.

| Answer | Reason |
| --- | --- |
| 403 `model_not_allowed` | The model is not in `models` |
| 404 `unknown_endpoint` | The gateway does not serve this address of the provider |
| 400 `bad_request` | The body is not JSON, names no model, holds a field twice, or `Model` in place of `model` |
| 400 `background_not_supported` | The tokens of a background call cannot be counted |
| 413 `request_too_large` | The body is too large |
| 503 `provider_key_missing` | The file of `secret` is missing |

## agent-guard

<!-- plugin: agent-guard -->

An agent that turns in circles spends tokens for nothing. This plugin reads the history that the agent sends with each call,
and stops it when the same call comes back too often. It needs `llm-proxy`.

```yaml
plugins:
  - name: guard
    plugin: agent-guard
    service: openai
    config:
      max_repeats: 5
      max_calls: 200
```

<!-- settings: agent-guard -->

- An agent that waits for something, and asks for its state again and again, looks like a loop: raise `max_repeats` for it.
- When the history stays at the provider, the gateway does not see the loops. The limits of the session still apply.
- A client can leave its session out. To limit a client, use `token-budget`.

| Answer | Reason |
| --- | --- |
| 400 `agent_loop_detected` | The same tool was called `max_repeats` times in a row with the same arguments |
| 429 `session_limit_reached` | The session reached `max_calls` or `max_tokens` |

## token-budget

<!-- plugin: token-budget -->

Each consumer has its own count, so one client cannot spend the budget of the others. It needs `llm-proxy`. Bind it to a
consumer to give this one another amount:

```yaml
plugins:
  - name: default-budget
    plugin: token-budget
    service: openai
    config:
      budgets:
        - { window: day, tokens: 500000 }
        - { window: month, tokens: 5000000 }
      alert_at: 0.8
  - name: budget-of-ann
    plugin: token-budget
    service: openai
    consumer: ann
    config:
      budgets:
        - { window: month, tokens: 20000000 }
```

<!-- settings: token-budget -->

- A call that has started is never cut: the last one can go past the budget.
- `shared` needs a Redis, see [Operating Soaig](../operations.md#quotas-shared-between-gateways). For a budget by month, use one
  that writes to disk.
- With `weights`, a token counts according to its price. The input that comes from the cache of the provider often costs less.
- The answers carry `X-Token-Budget-Limit`, `X-Token-Budget-Remaining` and `X-Token-Budget-Reset`, for the budget that is the
  closest to its end.

| Answer | Reason |
| --- | --- |
| 429 `token_budget_exceeded` | Nothing is left. `Retry-After` gives the seconds before the next window |

## llm-cache

<!-- plugin: llm-cache -->

The provider is not called, and the answer costs no token. It needs `llm-proxy`.

```yaml
plugins:
  - name: openai-cache
    plugin: llm-cache
    service: openai
    config:
      ttl: 3600
```

<!-- settings: llm-cache -->

It helps when the same request comes back: tests of an agent, embeddings of documents that did not change. It does not help a
conversation, where each message makes a new request. One more space also makes a new request: Soaig never compares the meaning
of two prompts here, so a client never receives the answer to another question. [`semantic-cache`](#semantic-cache) does it.

Streams are kept too, and come back as streams. An answer that was cut is never kept, nor a call where the provider runs its own
tools, such as a web search. A client that wants a new answer sends the header `Cache-Control: no-cache`.

With `shared`, the answers are in clear in Redis: protect it with a password and TLS. If Redis stops, the calls go on to the
provider.

## semantic-cache

<!-- plugin: semantic-cache -->

An agent, written with LangChain for instance, calls the model several times for one question, and its tools in between. Soaig
keeps the final answer: when the question comes back in other words, the agent receives it at once. Nothing changes in its code. It
needs `llm-proxy`.

```yaml
plugins:
  - name: support-questions
    plugin: semantic-cache
    service: openai
    config:
      mode: observe
      ttl: 86400
      embeddings: { provider: openai, model: the-name-of-an-embedding-model }
      judge: { provider: openai, model: the-name-of-a-small-model }
      tools: [search_docs]
```

<!-- settings: semantic-cache -->

It helps where questions come back: support, FAQ, search in a documentation. It does almost nothing for an agent that acts, or
that reads the data of one person. For requests that are exactly the same, [`llm-cache`](#llm-cache) is enough. Both work together.

**Start by observing.** With `mode: observe`, the default, nothing is served: the logs and the metric
`soaig_semantic_cache_requests_total` tell what would have been. Turn on `log_questions` to read the pairs of questions, then
choose `mode: serve` when they suit you.

A question gets the answer of another one when all of this is true:

1. The rest of the request is the same: model, instructions, tools, options and earlier messages.
2. Its words are the same, or the model of `embeddings` finds both questions close.
3. Both hold the same numbers and the same addresses: "sales of 2025" is not "sales of 2026".
4. If the words differ, the model of `judge` says that both want the same answer.

**Only list in `tools` the tools whose result is the same for everyone and that change nothing.** The answer of an agent that called
another tool is never kept, because the gateway knows the key of the agent, not the person who talks to it.

- A judge can be wrong. On 20 pairs of questions written for the test, Qwen2.5 3B accepted none of the 10 wrong ones and
  refused 5 of the 10 good ones.
- The providers of `embeddings` and `judge` receive the questions. Choose `ollama` to keep them on your machines.
- The tokens of these two models are in the metric `soaig_semantic_cache_tokens_total`, and count in no
  [`token-budget`](#token-budget).
- Each gateway keeps up to 1,000 questions for one agent and one client, in its memory. A restart empties it.
- The Responses API of OpenAI goes through without the cache.
