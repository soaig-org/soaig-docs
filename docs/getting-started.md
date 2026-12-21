---
title: "Getting started: an API gateway with Docker"
description: "Start Soaig with Docker in a few minutes, call a protected API, then change the configuration."
---

# Getting started

!!! warning "Development version"
    No image is published yet: `start.sh` builds Soaig from its sources, and only needs Docker.
    Do not use it in production.

You need Git, Docker with Compose v2, and the ports 8000, 8001 and 8100 free on your machine.

## Start

```bash
git clone https://github.com/soaig-org/soaig-core
cd soaig-core
./start.sh
```

This starts a gateway, the control plane, PostgreSQL, Valkey and a test API, with the configuration of
[`examples/orders.yaml`](https://github.com/soaig-org/soaig-core/blob/main/examples/orders.yaml): one
route, an API key, a quota and metrics.

## Call the API

```bash
curl -H 'X-API-Key: demo-key-do-not-use-in-production' http://localhost:8000/orders/42
```

The test API answers with a description of the request it received. Without the key, the gateway answers
in its place, with a `401` status:

```json
{"error": {"code": "unauthorized", "message": "An API key is required."}}
```

| Address | What it serves |
| --- | --- |
| `http://localhost:8000` | The gateway |
| `http://localhost:8001` | The [Admin API](admin-api.md) |
| `http://localhost:8100/metrics` | The metrics of the gateway |

## Change the configuration

The configuration is a YAML file that you can keep in Git. This one puts a quota on an API.
Replace `orders.internal` and `8080` with the address of yours:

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
  - name: orders-quota
    plugin: rate-limiting
    route: orders
    config:
      limits:
        - { window: second, limit: 20 }
```

`soaigctl` checks it, shows what would change, then applies it. Until the first release, build it with Go:

```bash
go build -o /usr/local/bin/soaigctl ./cmd/soaigctl
export SOAIG_ADMIN_TOKEN=$(sed -n 's/^SOAIG_ADMIN_TOKEN=//p' deploy/dev/.env)

soaigctl validate soaig.yaml
soaigctl apply --dry-run soaig.yaml
soaigctl apply soaig.yaml
```

!!! warning "A section is complete"
    A section that is present in the file replaces the existing one: what it does not list is deleted. A
    section that is missing is left alone. Look at the dry run first.

You can also change one object at a time with the [Admin API](admin-api.md).

## Without a control plane

A gateway can run alone, from a file, without a database:

```bash
./start.sh --standalone
```

| Mode | What you run | Suited to |
| --- | --- | --- |
| Standalone | The gateway and one file, read at startup | A first try, a small setup |
| Connected | Gateways, a control plane and PostgreSQL | Several gateways, changes without restart |

## Other commands

| Command | Effect |
| --- | --- |
| `./start.sh --obs` | Also starts Prometheus and Grafana |
| `./start.sh logs` | Follows the logs |
| `./start.sh stop` | Stops everything and keeps the data |
| `./start.sh reset` | Stops everything and deletes the data |

## If it does not start

- `Docker is not running`: start Docker, then run the script again.
- `The gateway has no configuration`: `./start.sh logs` says why.
- You want to start from scratch: `./start.sh reset`, which deletes the data, then `./start.sh`.

Still stuck? Ask on [Discord](https://discord.gg/WNWESv4jex) or open an
[issue](https://github.com/soaig-org/soaig-core/issues).

Next: health checks, HTTPS and shared quotas, in [Operating Soaig](operations.md).
