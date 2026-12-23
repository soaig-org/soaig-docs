---
title: "AI plugins: MCP, LLM providers, tokens"
description: "Open your APIs to AI agents over MCP, call LLM providers with a key that stays in the gateway, and set token budgets."
---

# AI plugins

`mcp` opens your APIs to AI agents. The three others work together, on a service that calls a model: [AI
gateway](../ai-gateway.md#llm-gateway) shows a complete example. None of them applies to a whole workspace.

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
