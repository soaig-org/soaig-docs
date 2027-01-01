---
title: "Services, routes and soaigctl"
description: "Describe your APIs to Soaig: services, routes, upstreams, consumers and keys, how a request finds its route, and the commands of soaigctl."
---

# Services and routes

A **service** is one of your APIs. A **route** says which requests go to it. Write them in a YAML file, in the
[portal](portal.md) or with the [Admin API](admin-api.md): the fields are the same everywhere.

```yaml
format: soaig/v1

services:
  - name: orders
    protocol: https
    host: orders.internal
    path: /api

routes:
  - name: orders
    service: orders
    hosts: [api.example.com, "*.shop.example.com"]
    paths: [/orders]
```

A call to `https://api.example.com/orders/42` reaches `https://orders.internal/api/42`.

## Which route takes a request

A route needs at least hosts or paths. It takes a request that matches **all** its conditions:

| Field | What matches |
| --- | --- |
| `hosts` | An exact host, or `*.example.com` for every host under `example.com`, but not `example.com` itself. Without any, every host, or the ones [reserved for the workspace](admin-api.md#reserve-hosts-for-a-workspace) |
| `paths` | The start of the path, by whole segments: `/orders` takes `/orders` and `/orders/42`, not `/orders-old` |
| `path_type` | `prefix`, by default. With `exact`, `/orders` only takes `/orders`, not `/orders/42` nor `/orders/`. Since version 0.8.0 |
| `schemes` | `[http]` or `[https]`: how the client calls. Without it, both. Since version 0.10.0 |
| `methods` | One of the methods, such as `[GET, HEAD]`. Without any, all of them |
| `headers` | Each header, with one of its values: `{ X-Version: [beta, next] }` |

When several routes match, the most precise one wins, in this order:

1. An exact host, then the longest host with a `*`, then a route without host.
2. An exact path, then the longest one.
3. The highest `priority`, which is `0` by default.
4. The most conditions on headers, then a condition on the method.

A request without a route gets a `404`, with the code `route_not_found`.

## What your API receives

| Field of the route | Default | Effect |
| --- | --- | --- |
| `strip_path` | `true` | Removes the path of the route before the call: `/orders/42` becomes `/42`. `false` keeps it |
| `preserve_host` | `false` | Sends the `Host` of the client, instead of the one of the service |

The `path` of the service is then added in front. Your API also gets `X-Forwarded-For`, `X-Forwarded-Host`, `X-Forwarded-Port` and
`X-Forwarded-Proto`, which tell what the client called.

## Fields of a service

| Field | Default | Meaning |
| --- | --- | --- |
| `name` | required | Unique in the workspace. It never changes |
| `host` | required | Name of your API. It is also the `Host` header and the name checked in its certificate |
| `protocol` | `http` | `http`, `https`, `grpc` or `grpcs`. WebSocket works with the first two |
| `client_certificate` | none | Certificate that the gateway shows to the API, for [mutual TLS](operations.md#mutual-tls) |
| `authorities` | public ones | Who signs the certificate of the API, in PEM. With `https` |
| `workspace_authority` | `false` | Accepts the [certificates that Soaig signed](internal-certificates.md) for the servers of the workspace, next to `authorities`. With `https` |
| `port` | 80, or 443 with TLS | Port of your API |
| `path` | `/` | Added in front of every path |
| `upstream` | none | [Several addresses](operations.md#health-checks) that share the traffic, in place of `host` |
| `enabled` | `true` | `false` [stops the service](operations.md#stop-a-service-for-a-while): its requests get a `503` |
| `notes` | none | What people should know about it, up to 4,096 characters |

A route and a consumer have `notes` too: why it exists, who to ask, what to check before a change. Everyone who reads the workspace sees
them, so write no secret there. The gateways never receive them.

A service also has its [timeouts and retries](operations.md#timeouts-and-retries), and its
[largest request body](operations.md#largest-request-body). A route has `enabled` too, and can replace the timeouts and the retries.

In an upstream, each target has a `weight` from 0 to 100, `1` by default. A target with twice the weight gets twice the requests, and `0`
sends it nothing more.

## Consumers and keys

A **consumer** is an application, a partner or a person that calls your APIs. A plugin such as [`key-auth`](plugins/access.md#key-auth)
recognizes it.

```yaml
consumers:
  - name: mobile-app
    custom_id: "4821"
    groups: [partners]

keys:
  - name: mobile-app-2026
    consumer: mobile-app
    sha256: 4c9c103750da7864e8841dded84364f347c3d247a4dd2c91398edcc980dbfd82
    expires_at: "2027-01-01T00:00:00Z"
```

- `custom_id` is its identifier in your own systems. The plugin [`jwt`](plugins/access.md#jwt) can find it by this value.
- `groups` give rights, with the plugin [`acl`](plugins/access.md#acl).
- A key is never stored: the file only holds its SHA-256. `soaigctl key` creates a key and gives this hash.

The [plugins](plugins.md) come in the same file, bound to the workspace, a service, a route or a consumer.

## The command line

`soaigctl` is one program without anything to install around it. Take it from the
[releases of soaig-core](https://github.com/soaig-org/soaig-core/releases), or use the one of the image of the gateway.

| Command | What it does |
| --- | --- |
| `soaigctl validate soaig.yaml` | Checks files, without calling anything |
| `soaigctl apply --dry-run soaig.yaml` | Shows what would change |
| `soaigctl apply soaig.yaml` | Brings the workspace to the state of the file |
| `soaigctl key` | Creates an API key and its hash |
| `soaigctl tools orders openapi.yaml` | Turns an OpenAPI document into [MCP tools](ai-gateway.md#exposing-an-api-in-one-click) |
| `soaigctl join-token`, `soaigctl remove-gateway` | [Adds a gateway](deployment.md#2-start-a-gateway), or [refuses one](deployment.md#refuse-a-stolen-gateway) |
| `soaigctl certs` | Issues or refuses the [certificates of the gateways](deployment.md#with-files-instead-of-tokens), without a token |
| `soaigctl plugin install` | Installs a plugin of the [marketplace](marketplace.md) for a gateway without control plane |

`apply` reads the address of the control plane in `SOAIG_ADMIN_URL`, `http://localhost:8001` by default, and a token in
`SOAIG_ADMIN_TOKEN`. A file can name its `workspace`: without it, this is `default`.

!!! warning "A section is complete"
    A section that is present in the file replaces the existing one: what it does not list is deleted. A section that is missing is
    left alone. Look at the dry run first.

`validate` only knows the plugins of the image. For a file with plugins of the [marketplace](marketplace.md), use
`apply --dry-run`: the control plane checks the file with the plugins that it installed.

In a pipeline, `validate` on each change and `apply` once it is merged are enough. A command that fails ends with a status that is not
zero, and says what is wrong:

```text
the configuration is not valid:
route/orders: service: service "orderz" does not exist
```
