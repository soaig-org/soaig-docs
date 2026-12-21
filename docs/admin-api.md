---
title: "Admin API: configure the gateway over REST"
description: "The Soaig Admin API: authentication, resources, examples with curl and state of the gateways."
---

# Admin API

The control plane serves a REST API, which `soaigctl` uses too. Its full contract is
[`api/openapi.yaml`](https://github.com/soaig-org/soaig-core/blob/main/api/openapi.yaml), also served by a
running control plane at `/openapi.yaml`.

!!! warning "Keep it private"
    The Admin API speaks plain HTTP. Keep it on a private network or behind a TLS proxy. It has one
    administrator token for now: users and roles come later.

## First call

In development, `start.sh` creates the token:

```bash
export SOAIG_ADMIN_TOKEN=$(sed -n 's/^SOAIG_ADMIN_TOKEN=//p' deploy/dev/.env)
curl -X POST http://localhost:8001/v1/workspaces/default/services \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"name": "httpbin", "protocol": "https", "host": "httpbin.org"}'
```

## Resources

They live under `/v1/workspaces/{workspace}/`. Each one can be listed, created, read, replaced and deleted.

| Resource | What it is |
| --- | --- |
| `services` | An API behind the gateway |
| `routes` | The requests that go to a service |
| `upstreams` | A set of addresses that share the traffic of a service |
| `consumers` | An application or a person that calls the APIs |
| `keys` | An API key of a consumer |
| `plugins` | A [plugin](plugins.md), bound to a workspace, a service, a route or a consumer |

`PUT /v1/workspaces/{workspace}/config` applies a whole file at once. With `?dry_run=true`, it only lists
the changes.

## Checked before it is saved

A change is checked as a whole. A configuration that a gateway could not run is refused, with the list of
its problems. An accepted one publishes a new version, which the gateways apply within seconds.

## State of the platform

| Address | What it tells |
| --- | --- |
| `GET /v1/data-planes` | The gateways and their state |
| `GET /v1/snapshot` | The version of the active configuration |
| `GET /v1/plugins` | The available plugins and the schema of their configuration |
| `GET /healthz`, `GET /readyz` | Whether the process runs, whether the database answers |
