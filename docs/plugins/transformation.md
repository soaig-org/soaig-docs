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

Use it when your clients and your API do not write the same JSON: other names, fewer fields, a total to compute. A filter in the
language of [jq](https://jqlang.org/manual/) says how to go from one to the other.

```yaml
plugins:
  - name: orders-format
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

The client sends this order, and the API receives `{"id":42,"total":112.3}`:

```json
{"order": {"number": 42, "items": [{"price": 49.9, "quantity": 2}, {"price": 12.5, "quantity": 1}]}}
```

Give `request`, `response`, or both. The form of the portal runs your filter on an example while you write it. A filter with a
mistake is refused, with its line and its column.

<!-- settings: data-mapper -->

- Only JSON: a body of another kind is refused. A request without a body goes through, and so do the errors of your API.
- A filter gives one document. To make a list, put it between `[` and `]`.
- With `response`, the client waits for the whole answer: no streams and no WebSocket on this route.
- When a filter fails, the original document is never sent instead, because the filter may hide a part of it. The client receives
  `mapping_failed`, with the status 422 for its request and 502 for the answer of your API.
- A filter that takes too much time or memory is stopped, with the status 503. The other requests go on.
