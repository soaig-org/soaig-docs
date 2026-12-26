---
title: "Quick start: an API gateway with Docker"
description: "Start Soaig on your computer with Docker in a few minutes, publish an API with a key and a quota, and follow it in the portal."
---

# Quick start

Start Soaig on your computer, publish a first API with a key and a quota, then see it in the portal.

!!! warning "Early version"
    Version 0.8 is there to try Soaig. It is not ready for production before version 1.0.

To look around first without installing anything, open the [live demo](https://demo.soaig.org/portal/): a real gateway in front of
a sample API, that you can only read.

You need Docker with Compose v2, a terminal (on Windows, the one of WSL), and the ports 8000 and 8001 free.

## 1. Start Soaig

```bash
mkdir soaig && cd soaig
curl -fsSLO https://soaig.org/assets/quick-start/compose.yaml
echo "SOAIG_ADMIN_TOKEN=$(openssl rand -hex 32)" > .env
docker compose up --detach --wait
```

The [Compose file](assets/quick-start/compose.yaml) starts the published images: a gateway, the control plane with its portal,
PostgreSQL, and `hello`, a small test API. The third line creates your administrator token, in the file `.env`.

## 2. Publish an API

This file sends `/hello` to the test API, asks for a key, and accepts 5 requests per minute:

```bash
cat > hello.yaml <<'EOF'
format: soaig/v1

services:
  - { name: hello, host: hello, port: 80 }

routes:
  - { name: hello, service: hello, paths: [/hello] }

consumers:
  - { name: my-app }

keys:
  # SHA-256 of "demo-key-do-not-use-in-production"
  - name: my-app-key
    consumer: my-app
    sha256: 4c9c103750da7864e8841dded84364f347c3d247a4dd2c91398edcc980dbfd82

plugins:
  - { name: hello-key, plugin: key-auth, route: hello }
  - name: hello-quota
    plugin: rate-limiting
    route: hello
    config:
      limits:
        - { window: minute, limit: 5 }
EOF
docker compose run --rm -T soaigctl apply - < hello.yaml
```

`soaigctl`, the command line of Soaig, sends it to the control plane. The gateway applies it within seconds, without a restart.

## 3. Call it

```bash
curl -H 'X-API-Key: demo-key-do-not-use-in-production' http://localhost:8000/hello
```

The test API answers with a description of the request that it received. The gateway answers in its place:

- without the key, with a `401` status;
- from the sixth request in the same minute, with a `429` status.

## 4. Open the portal

Open <http://localhost:8001/portal/>, choose **Sign in with the administrator token**, and paste the value that is in `.env`. You
find there the service, the route and the plugins that you just created, and you can change them. The [manual](portal.md)
shows every screen.

## Put your own API behind it

For an API that runs on your computer, the gateway calls it `host.docker.internal`. Change the service in `hello.yaml`, here
for the port 3000:

```yaml
services:
  - { name: hello, host: host.docker.internal, port: 3000 }
```

On Linux, this API must listen on `0.0.0.0`, not only on `127.0.0.1`. Look at what would change, then apply it:

```bash
docker compose run --rm -T soaigctl apply --dry-run - < hello.yaml
docker compose run --rm -T soaigctl apply - < hello.yaml
```

!!! warning "A section is complete"
    A section that is present in the file replaces the existing one: what it does not list is deleted. A
    section that is missing is left alone. Look at the dry run first.

You can also change one object at a time in the [portal](portal.md) or with the [Admin API](admin-api.md).

## Stop

| Command | Effect |
| --- | --- |
| `docker compose down` | Stops everything and keeps the data |
| `docker compose down --volumes` | Stops everything and deletes the data |

## Without a control plane

A gateway can also run alone, from a file, without a database. Stop the quick start first: it uses the same port. This gateway
publishes httpbin.org on `/httpbin`:

```bash
cat > soaig.yaml <<'EOF'
format: soaig/v1
services:
  - { name: httpbin, protocol: https, host: httpbin.org }
routes:
  - { name: httpbin, service: httpbin, paths: [/httpbin] }
EOF
docker run --rm -p 8000:8000 -e SOAIG_CONFIG=/soaig.yaml \
  -v "$PWD/soaig.yaml:/soaig.yaml:ro" ltoinel/soaig-gateway:0.8.0
```

Then, in another terminal:

```bash
curl http://localhost:8000/httpbin/get
```

| Mode | What you run | Suited to |
| --- | --- | --- |
| Standalone | The gateway and one file, read at startup | A first try, a small setup |
| Connected | Gateways, a control plane and PostgreSQL | Several gateways, changes without restart |

## From the sources

To change the code of Soaig, start it from its repository. You need Git, and the first build takes longer:

```bash
git clone https://github.com/soaig-org/soaig-core
cd soaig-core
./start.sh
```

The token of the portal is then in `deploy/dev/.env`. `./start.sh --obs` adds Prometheus and Grafana, and `./start.sh help` lists
the other commands. The [development guide](https://github.com/soaig-org/soaig-core/blob/main/docs/development.md) has the tour
of the code.

## If it does not start

- `port is already allocated` or `address already in use`: choose other ports, for example with
  `SOAIG_GATEWAY_PORT=9000 SOAIG_ADMIN_PORT=9001 docker compose up --detach --wait`.
- `create the file .env first`: run the commands in the folder of `compose.yaml`, after the one that creates `.env`.
- Anything else: `docker compose logs` says why.

Still stuck? Ask on [Discord](https://discord.gg/WNWESv4jex) or open an
[issue](https://github.com/soaig-org/soaig-core/issues).

Next: [where to run the control plane](deployment.md) for a real installation, then health checks, HTTPS and shared quotas in
[Operating Soaig](operations.md).
