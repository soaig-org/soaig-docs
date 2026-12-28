---
title: "Transformation plugins: headers and JSON"
description: "Change the headers, the URL parameters and the JSON of the requests and of the responses, without a change in your API."
---

# Transformation plugins

They change the headers, the parameters and the JSON that pass, without a change in your API.

## request-transformer

<!-- plugin: request-transformer -->

Use it to tell your API what it expects, such as a version, or to remove what it should not receive.

```yaml
plugins:
  - name: orders-version
    plugin: request-transformer
    route: orders
    config:
      headers:
        set: { X-Api-Version: "2" }
      query:
        remove: [debug]
```

<!-- settings: request-transformer -->

`headers` or `query` is required. The values are fixed: they cannot come from the request.

Since version 0.10.0, `headers.add` keeps the values that the client sent and adds yours after a comma, where `headers.set` replaces them. An
older gateway ignores it.

## response-transformer

<!-- plugin: response-transformer -->

Use it to hide what your server says about itself, or to add a security header to every answer.

```yaml
plugins:
  - name: safe-headers
    plugin: response-transformer
    service: orders
    config:
      headers:
        remove: [X-Powered-By]
        set: { X-Content-Type-Options: nosniff }
```

<!-- settings: response-transformer -->

## data-mapper

<!-- plugin: data-mapper -->

Use it when your clients and your API do not name things the same way, or to hide a part of an answer. The filters are written in the
language of [jq](https://jqlang.org/manual/).

```yaml
plugins:
  - name: order-format
    plugin: data-mapper
    route: orders
    config:
      request:
        filter: |
          {
            id: .order.number,
            total: ([.order.items[] | .price * .quantity] | add)
          }
      response:
        filter: "{ reference: .id, state: (.status | ascii_downcase) }"
```

When the client sends this, your API receives `{"id":42,"total":112.3}`:

```json
{"order": {"number": 42, "items": [{"price": 49.9, "quantity": 2}, {"price": 12.5, "quantity": 1}]}}
```

<!-- settings: data-mapper -->

Give `request`, `response` or both. The form of the [portal](../portal.md) runs the filter on your example while you write it. The
Admin API does the same:

```bash
curl -X POST http://localhost:8001/v1/filters/preview \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"filter": "{ reference: .id }", "input": "{\"id\": 42}"}'
```

A filter gives one document: to make a list, put it between `[` and `]`. A filter with a mistake is refused, with its line and its
column.

A request without a body goes through, and an error of your API reaches the client as it is. When a filter cannot do its work, the
original document is never sent instead:

| Answer | Reason |
| --- | --- |
| 400 `invalid_json` | The body of the client is not JSON |
| 422 `mapping_failed` | The body of the client does not suit the filter |
| 413 `request_too_large` | The body of the client is over `max_body_size` |
| 502 `mapping_failed` | The answer of your API is not JSON, or does not suit the filter |
| 502 `response_too_large` | The answer of your API is over `max_body_size` |
| 503 `mapping_unavailable` | The filter took more than `timeout`, or too much memory |

!!! warning "With `response`, the client waits for the whole answer"
    The route has no streams and no WebSocket any more, and the `fallbacks` of `llm-proxy` do not apply.
