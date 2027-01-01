---
title: "Quick start: an API gateway with Docker"
description: "Start Soaig with Docker in three commands, on a computer or a server, and publish a first API with a key from the portal."
---

# Quick start

Start Soaig on your computer or on a server, create your account, and publish a first API protected by a key.

!!! warning "Early version"
    Version 0.12 is there to try Soaig. It is not ready for production before version 1.0.

To look around first without installing anything, open the [live demo](https://demo.soaig.org/): a real gateway in front of
a sample API, that you can only read.

You need Docker with Compose v2, a terminal (on Windows, the one of WSL), and the ports 8000, 8001 and 8443 free.

## 1. Start Soaig

```bash
mkdir soaig && cd soaig
curl -fsSLO https://soaig.org/compose.yaml
docker compose up --detach --wait
```

The [Compose file](compose.yaml) starts the published images: a gateway, the control plane with its portal, and PostgreSQL. There is
nothing to fill in, and everything only listens on your machine. The containers only have the rights that they need: a read-only file
system, no capability of Linux, and at most 2 GB of memory and 512 processes each. Raise these limits in the file for a large installation.

## 2. Create your account

```bash
docker compose exec control-plane soaig-control-plane admin-link
```

Open the link that this command writes, and choose your name and your password: you are the first administrator. The link works once,
for an hour. If you lose your password one day, the same command gives you a new link.

The next time that you sign in, the portal asks you to scan a QR code with an authenticator application: a password alone is not enough.
An administrator can [change this rule](admin-api.md#two-factor-authentication).

## 3. Publish an API

In the portal, choose **Publish an API**. Give the address of your API, or take the sample if you have none at hand. Keep the path
`/hello` and the key: Soaig creates everything at once.

For an API that runs on the same machine, write `host.docker.internal` instead of `localhost`, such as
`http://host.docker.internal:3000`. On Linux, this API must listen on `0.0.0.0`, not only on `127.0.0.1`.

## 4. Call it

The portal shows your key, once, and the `curl` command to copy. Without the key, the gateway answers in the place of the API, with a
`401` status.

## 5. Limit the calls

Open the service, then its tab **Plugins**, and add `rate-limiting` with a limit of 5 calls per minute: the sixth one receives a
`429` status. The [catalog](plugins.md) has the other plugins, and the [manual](portal.md) shows every screen.

The page **Configuration** shows the whole workspace as one file, to keep in Git or to edit. The same limit is there:

```yaml
plugins:
  - name: hello-quota
    plugin: rate-limiting
    service: hello
    config:
      limits:
        - { window: minute, limit: 5 }
```

[`soaigctl`](configuration.md#the-command-line), the command line of Soaig, applies the same file.

## On a server

The same file is enough. Open the gateway to the network with a file `.env` beside it:

```bash
cat > .env <<'EOF'
SOAIG_GATEWAY_ADDRESS=0.0.0.0
SOAIG_GATEWAY_PORT=80
SOAIG_GATEWAY_HTTPS_PORT=443
EOF
docker compose up --detach --wait
```

The portal stays private: it speaks plain HTTP, and only accepts a sign-in from `localhost` that way. Reach it from your computer with a tunnel, then open <http://localhost:8001/portal/>:

```bash
ssh -L 8001:localhost:8001 user@server.example.com
```

For the HTTPS of your APIs, see [Operating Soaig](operations.md). Save the database and the keys of the installation, always together,
and keep the two files in a safe place:

```bash
docker compose exec -T postgres pg_dump -U soaig soaig > database.sql
docker compose cp control-plane:/etc/soaig/tls - > keys.tar
```

To restore them in an empty installation, before its first start:

```bash
docker compose create
docker run --rm -i -v soaig_keys:/etc/soaig/tls postgres:17-alpine tar -x -C /etc/soaig < keys.tar
docker compose up --detach --wait postgres
docker compose exec -T postgres psql -qU soaig soaig < database.sql
docker compose up --detach --wait
```

For gateways on several machines, see [where to run the control plane](deployment.md).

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
  -v "$PWD/soaig.yaml:/soaig.yaml:ro" ghcr.io/soaig-org/soaig-gateway:0.12.0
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
- `The link is wrong, was used, or has expired`: run the command of the step 2 again.
- `holds no key`: the keys of this database are lost. Restore your copy of them, as [on a server](#on-a-server).
- Anything else: `docker compose logs` says why.

Still stuck? Ask on [Discord](https://discord.gg/WNWESv4jex) or open an
[issue](https://github.com/soaig-org/soaig-core/issues).

Next: [where to run the control plane](deployment.md) for a real installation, then health checks, HTTPS and shared quotas in
[Operating Soaig](operations.md).
