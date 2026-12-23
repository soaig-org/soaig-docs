---
title: "Transformation plugins: headers, parameters"
description: "Change the headers and the URL parameters of a request, or the headers of a response, without a change in your API."
---

# Transformation plugins

They change the headers and the parameters that pass, without a change in your API. The bodies stay as they are.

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
