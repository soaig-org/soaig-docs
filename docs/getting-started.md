---
title: "Getting started: an API gateway with Docker"
description: "Start Soaig with Docker in a few minutes, call a protected API, then change the configuration."
---

# Getting started

!!! warning "Early version"
    Version 0.5 is there to try Soaig. It is not ready for production before version 1.0.

You need Git, Docker with Compose v2, and the ports 8000, 8001 and 8100 free on your machine.

## Start

```bash
git clone https://github.com/soaig-org/soaig-core
cd soaig-core
./start.sh
```

The script builds Soaig from its sources, then starts a gateway, the control plane, PostgreSQL, Valkey and a test API, with the configuration of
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
| `http://localhost:8001/portal/` | The [admin portal](portal.md). Its token is in `deploy/dev/.env` |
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

`soaigctl` checks it, shows what would change, then applies it. Download it from the
[latest release](https://github.com/soaig-org/soaig-core/releases/latest), for Linux, macOS or Windows, or build it with
Go in the folder of soaig-core:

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

You can also change one object at a time in the [portal](portal.md) or with the [Admin API](admin-api.md).

## Without a control plane

A gateway can run alone, from a file, without a database. This one publishes httpbin.org on `/httpbin`, with
the [image of the gateway](https://hub.docker.com/r/ltoinel/soaig-gateway):

```bash
cat > soaig.yaml <<'EOF'
format: soaig/v1
services:
  - { name: httpbin, protocol: https, host: httpbin.org }
routes:
  - { name: httpbin, service: httpbin, paths: [/httpbin] }
EOF
docker run --rm -p 8000:8000 -e SOAIG_CONFIG=/soaig.yaml \
  -v "$PWD/soaig.yaml:/soaig.yaml:ro" ltoinel/soaig-gateway:0.6.0
```

It uses the same port as `start.sh`: run `./start.sh stop` first. Then, in another terminal:

```bash
curl http://localhost:8000/httpbin/get
```

| Mode | What you run | Suited to |
| --- | --- | --- |
| Standalone | The gateway and one file, read at startup | A first try, a small setup |
| Connected | Gateways, a control plane and PostgreSQL | Several gateways, changes without restart |

For the connected mode, see [where to run the control plane](deployment.md).

## Other commands

| Command | Effect |
| --- | --- |
| `./start.sh --standalone` | Starts the gateway alone, on the same example |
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
