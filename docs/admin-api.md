---
title: "Admin API: configure the gateway over REST"
description: "The Soaig Admin API: authentication, resources, examples with curl and state of the gateways."
---

# Admin API

The control plane serves a REST API, which `soaigctl` uses too. Its full contract is
[`api/openapi.yaml`](https://github.com/soaig-org/soaig-core/blob/main/api/openapi.yaml), also served by a
running control plane at `/openapi.yaml`.

!!! warning "Keep it private"
    The Admin API speaks plain HTTP. Keep it on a private network or behind a TLS proxy.
    `SOAIG_ADMIN_ALLOWED_IPS` also limits who can reach it, such as `10.0.0.0/8,192.0.2.7`.

## The portal

The control plane also serves a web interface, at `/portal/`: <http://localhost:8001/portal/> in development. It shows the
traffic of the gateways and edits their configuration, through the same API. Sign in with the administrator token, then
create an account for each person. `SOAIG_PORTAL=off` disables it. Its [manual](portal.md) shows every screen.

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

## Users and roles

Each person gets an account, with a role in each workspace. The role of the workspace `*` applies to all of them.

| Who | What they can do |
| --- | --- |
| Administrator | Everything: users, workspaces and every configuration |
| `editor` | Change the configuration of a workspace |
| `viewer` | Read it |

The administrator token creates the first account. The audit log then tells who changed what, with the content before
and after:

```bash
curl -X POST http://localhost:8001/v1/users \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"name": "ada", "password": "change me at once", "roles": {"default": "editor"}}'
curl "http://localhost:8001/v1/audit?workspace=default" -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN"
```

A script uses a token with a name and an end date, which has the rights of its user.

!!! warning "Workspaces share the routes"
    Workspaces share the hosts and the paths of the gateways: the route of an `editor` can take the traffic of another
    workspace. Only give this role to people that you trust with the whole gateway.

!!! warning "A viewer reads the secrets too"
    A secret written in the settings of a plugin is stored and returned as it is, see
    [the known limits](security.md#known-limits).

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
