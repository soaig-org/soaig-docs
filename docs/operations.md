---
title: "Operate the gateway: TLS, health, quotas"
description: "Operate Soaig: health checks, HTTPS certificates by host, quotas shared between gateways, load balancers and settings."
---

# Operating Soaig

!!! warning "Not ready for production before version 1.0"
    Versions before 1.0 are there to try Soaig. See the [roadmap](roadmap.md).

## Health checks

An upstream shares the traffic between several targets. With a health check, a target that fails gets no
traffic until it recovers.

```yaml
upstreams:
  - name: orders
    targets:
      - { host: orders-1.internal, port: 8080 }
      - { host: orders-2.internal, port: 8080 }
    health_check:
      path: /health

services:
  - name: orders
    host: orders.internal
    upstream: orders
```

A service uses it with `upstream`. Its `host` stays required: it is the name sent to your API.

| Setting | Default | Meaning |
| --- | --- | --- |
| `path` | `/` | Path to call. Any status below 400 is a success |
| `interval`, `timeout` | `5`, `2` | Seconds between two checks, and seconds to wait for an answer |
| `unhealthy_after` | `3` | Failures in a row before a target loses its traffic |
| `healthy_after` | `2` | Successes in a row before it gets traffic again |
| `protocol`, `host` | `http`, the target | Protocol, and name for the `Host` header and the certificate |

Each gateway runs its own checks. When every target fails, they all get traffic again.

## Sticky sessions and the least busy target

From version 0.13.0, an upstream can do more than share its requests in turn:

```yaml
upstreams:
  - name: shop
    keep_sessions: true
    balancing: least_requests
    targets:
      - { host: shop-1.internal, port: 8080 }
      - { host: shop-2.internal, port: 8080 }
```

| Setting | Default | Meaning |
| --- | --- | --- |
| `keep_sessions` | `false` | The requests of a browser go to the same target. For an application that keeps the sessions of its users in memory |
| `balancing` | `in_turn` | `least_requests` chooses the target that has the fewest requests in progress for its weight. For streams, WebSocket, or requests of very different lengths |

With `keep_sessions`, the gateway gives the browser a cookie, whose name begins with `soaig_server_`. Every gateway understands it, even one that has
just started: they share nothing.

- **To stop a server gently**, set its `weight` to `0`. It keeps its sessions and gets no new one. Remove it once its users are gone.
- **When a server fails**, another one takes its sessions. What the first one kept in memory is lost: a session in a shared store, such as
  Redis, is safer when your application can have one.
- **A client without cookies**, as most API clients are, may reach another target each time.

With `least_requests`, each gateway counts its own requests only.

In Kubernetes, give the name of a headless service as the only target: the gateway then finds each pod. Behind a usual service, and with the
[Ingress controller](kubernetes-ingress.md), Kubernetes chooses the pod itself and these settings do nothing.

A gateway may still call a pod that is gone until the answer of the DNS expires, 30 seconds by default in many clusters. Each try then waits
5 seconds, the default `connect_timeout`, and a request may fail. To avoid it, let your pods serve a little longer before they stop:

```yaml
spec:
  terminationGracePeriodSeconds: 45 # longer than the pause
  containers:
    - name: shop
      lifecycle:
        preStop:
          exec: { command: [sleep, "35"] }
```

!!! warning "Update every gateway first"
    A gateway older than 0.13.0 ignores these settings, and shares the requests in turn.

## HTTPS

| Variable | What it gives |
| --- | --- |
| `SOAIG_TLS_CERTIFICATE`, `SOAIG_TLS_KEY` | Files of the default certificate. They open port 8443 |
| `SOAIG_HTTPS` | `on` opens port 8443 without a default certificate. A host that has none then receives one that no client trusts |
| `SOAIG_CERTIFICATES_DIR` | Folder of the certificates by host: `<name>/tls.crt` and `<name>/tls.key` |

Replace a file to renew a certificate: the gateway applies it within 10 seconds, without restart.

The control plane can also give its certificates to each workspace: [yours](admin-api.md#your-certificate), or the ones that it obtains
and renews with [Let's Encrypt](admin-api.md#lets-encrypt). For the same host, a file of the gateway wins.

### Versions and ciphers of TLS

From version 0.5.0, the gateway accepts TLS 1.2 and 1.3 from the clients, with the ciphers of the
["intermediate" configuration](https://docs.tlsref.org/server-side-tls.html) that Mozilla started. TLS 1.0 and 1.1 are always
refused. Two variables make it stricter, or let an old client in:

| Variable | Default | Meaning |
| --- | --- | --- |
| `SOAIG_TLS_MIN_VERSION` | `1.2` | Oldest version accepted: `1.2` or `1.3` |
| `SOAIG_TLS_CIPHERS` | the "intermediate" ones | The only ciphers accepted, with their OpenSSL names |

For example, to accept nothing but AES with 256 bits:

```bash
SOAIG_TLS_CIPHERS=TLS_AES_256_GCM_SHA384,ECDHE-ECDSA-AES256-GCM-SHA384,ECDHE-RSA-AES256-GCM-SHA384
```

Give at least one cipher for each version that you accept. For TLS 1.2, take the one that fits your certificate: `ECDSA` or
`RSA`. The gateway does not start with a cipher that is unknown, or that has no forward secrecy, and its logs name it. These
settings are read when it starts, and apply to all its hosts.

### Mutual TLS

With mutual TLS, the client shows a certificate too. Soaig can ask your clients for one, and show one to an API that asks for it.
Update every gateway to 0.11.0 first: an older one keeps its last configuration as soon as you use it.

**Ask the clients of a workspace.** The workspace needs a [list of hosts](admin-api.md#reserve-hosts-for-a-workspace). Give the
certificates of the authorities that sign those of your clients, up to the root. In the portal, this is in the tab **Certificates** of the
workspace. With the Admin API:

```bash
jq -n --rawfile client_authorities clients-ca.crt '$ARGS.named' \
  | curl -X PUT http://localhost:8001/v1/workspaces/shop \
      -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d @-
```

The gateways now refuse a client without a good certificate with a `403`, and a call in HTTP too. `null` stops it. Your plugins still
run after this check, to know the consumer for instance.

**Let Soaig sign the certificates.** From version 0.12.0, you need no authority of your own. In the tab **Certificates**, an administrator
creates the authority of the workspace, then its editors create one certificate for each client. With the Admin API, in HTTPS or on
localhost:

```bash
workspace=http://localhost:8001/v1/workspaces/shop
curl -X POST $workspace/client-authority -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d '{}' \
  | jq -r .certificate > clients-ca.crt
curl -X POST $workspace/client-certificates -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"name": "partner", "days": 90}' | jq -r '.certificate + .private_key' > partner.pem
```

Give `clients-ca.crt` in `client_authorities`, as above, once your clients have their certificates: nothing changes for them before.
Your own authorities can stay next to it. The client then calls with `curl --cert partner.pem https://...`.

- Soaig shows the private key once and does not keep it. A client that wants to keep its key sends a certificate request (CSR), in the
  field `request`.
- A certificate lives for 90 days, or up to 365 with `days`. Soaig opens a [problem](portal.md#receive-the-problems-by-email) before the
  end. To renew it, create another one with the same name, then revoke the old one.
- To revoke a certificate, use the button of its line, or `DELETE` on `client-certificates/<serial>`. The gateways refuse it within
  seconds. Update every gateway to 0.12.0 first.
- If the key of the authority may be known, or `encryption.key` is lost, replace the authority: the gateways refuse every certificate that
  it signed.
- An authority that you replaced or deleted cannot come back in `client_authorities`: the clients that it revoked would come back too.
- Another workspace may use this authority. Whoever edits the first workspace can then let clients in the other one.

**Refuse a revoked client.** From version 0.12.0, give the revocation list (CRL, version 2, in PEM) of your authority too, in the same tab or with
the Admin API. The lists of several authorities go in the same file, up to 256 KiB:

```bash
jq -n --rawfile client_revocations clients-ca.crl '$ARGS.named' \
  | curl -X PUT http://localhost:8001/v1/workspaces/shop \
      -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d @-
```

The gateways refuse these clients at once with a `403`, even on a connection that is already open. Update every gateway to 0.12.0 first.
Send the new list each time your authority revokes a certificate: Soaig does not download it, and keeps the last one until you replace it.

**Show a certificate to a service.** Add it to the workspace like [any other](admin-api.md#your-certificate), with `"purpose": "client"`, then
name it in the service:

```yaml
services:
  - name: bank
    protocol: https
    host: api.bank.example
    client_certificate: partner
```

You can also keep it on the gateway, without the control plane: put the certificate and its key, in PEM, in the file
`<workspace>/partner` of [`SOAIG_SECRETS_DIR`](settings.md). This file wins. Without the certificate, the call fails with a `503`.

If the API has a certificate of a private authority, add this authority to the service, in `authorities`. It then replaces the public ones.

!!! note "What it does not do"
    - Nothing works behind a load balancer that ends TLS: the gateway does not see the certificate of the client.
    - It does not ask the authority about each certificate (OCSP), and nothing warns you when a revocation list is late.
    - The revocation lists are for your clients, not for the certificates of the services.
    - A client certificate does not become a consumer.
    - `authorities` does not work with `grpcs`. `client_certificate` does.
    - The [health checks](#health-checks) in HTTPS show no certificate, and only accept public authorities. Check in HTTP instead.

## Quotas shared between gateways

By default, each gateway counts on its own. To count together:

1. Set `SOAIG_REDIS_URL` on every gateway, with the address of a Redis or a Valkey, such as
   `rediss://user:password@redis:6379/0`. Redis Cluster is not supported yet.
2. Set `shared: true` on the [rate-limiting](plugins/traffic.md#rate-limiting) plugin.

The gateways synchronize in the background, so a limit can be passed by the requests of a quarter of a
second. If Redis stops, the traffic goes on and each gateway counts alone.

## Behind a load balancer

Set `SOAIG_TRUSTED_PROXIES` to the addresses of your load balancers, such as `10.0.0.0/8`. The gateway then
reads the address of the client in `X-Forwarded-For`. It ignores this header from anyone else.

From version 0.5.0, it also reads `X-Forwarded-Proto` from these addresses. When the load balancer ends HTTPS, your APIs then
receive `https` and the port 443, as the client called them. The load balancer must replace the `X-Forwarded-Proto` that a
client sends, not add to it.

## Stop a service for a while

From version 0.5.0, set `enabled: false` on a service or on a route, or use its switch in the
[portal](portal.md#stop-a-service-or-a-route). Its requests get a 503, and no other route takes them. The settings stay, and
`enabled: true` starts it again. The health checks go on: you see whether the API is ready before you start it.

## Timeouts and retries

A service has its timeouts, in milliseconds, and its number of retries. A route can replace each of them:

```yaml
services:
  - name: orders
    host: orders.internal
    connect_timeout: 2000
    read_timeout: 10000
    retries: 2

routes:
  - name: orders
    service: orders
    paths: [/orders]
  - name: reports
    service: orders
    paths: [/reports]
    read_timeout: 120000
    retries: 0
```

| Setting | Default of a service | Meaning |
| --- | --- | --- |
| `connect_timeout` | `5000` | Longest wait to connect |
| `write_timeout` | `60000` | Longest wait between two writes of the request |
| `read_timeout` | `60000` | Longest wait without any byte of the answer |
| `retries` | `2` | Other attempts after a failure, from 0 to 10 |

The gateway tries again when it cannot connect, gets no answer in time, or gets a 502, 503 or 504. It uses another
target of the upstream when there is one. If every attempt fails, the client gets the last failure.

A `POST` or a `PATCH` that was already sent is never repeated: an order is not placed twice.

Timeouts apply to each attempt. With a `read_timeout` of 10 seconds and 2 retries, a client can wait 30 seconds.

## Largest request body

A service refuses a body above 10 MB, unless you set its own limit, in bytes:

```yaml
services:
  - name: files
    host: files.internal
    max_body_size: 52428800
```

| Variable of the gateway | Default | Meaning |
| --- | --- | --- |
| `SOAIG_MAX_BODY_SIZE` | `10m` | Limit of a service without `max_body_size` |
| `SOAIG_BODY_SIZE_CEILING` | `100m` | Largest `max_body_size` that the gateway applies |

A body sent without its length is stored up to the ceiling before it is refused.

## gRPC services

Since version 0.4.0, a service can speak gRPC. Its protocol is `grpc`, or `grpcs` with TLS. A route takes a whole
gRPC service, or one method:

```yaml
services:
  - name: orders
    protocol: grpc
    host: orders.internal
    port: 50051

routes:
  - name: orders
    service: orders
    paths: [/shop.v1.Orders]
  - name: cancel
    service: orders
    paths: [/shop.v1.Orders/Cancel]
```

Clients connect to the usual ports of the gateway, with or without TLS. Update every gateway to 0.4.0 before you add the
first gRPC service: an older one does not know this protocol.

- **Plugins.** Keys, tokens, groups, quotas, logs and metrics work. A refusal is an error of gRPC, such as
  `UNAUTHENTICATED`. The plugins that need a body or an HTTP answer do not work: `waf`, `request-size-limiting`, `mock` and
  the AI plugins. The control plane refuses a configuration that puts one of them on a gRPC route.
- **Streams.** They work in both directions. `read_timeout` ends a stream when the service sends nothing for 60 seconds:
  raise it for the ones that stay silent longer, up to an hour. A client that keeps its side open and sends nothing for an
  hour is cut too.
- **Sizes.** `max_body_size` does not apply. Your gRPC server limits each message. A call that announces a length above
  `SOAIG_BODY_SIZE_CEILING` is refused, but gRPC clients rarely announce one.
- **Retries.** Only a connection that failed is tried again. A call that was sent is never repeated.
- **Metrics.** The result of a call is counted as the HTTP status that means the same: `UNAVAILABLE` is a 503.

In an upstream, a health check with `protocol: grpc` calls the standard service `grpc.health.v1.Health` of each target.

gRPC-Web, for browsers, is not supported.

## Watch the load

A gateway shares its work between several workers, and each one uses one CPU at most. A full worker makes requests wait,
even when the machine looks idle.

The page of a gateway in the [portal](portal.md) shows the load of each worker over the last minute. The fleet marks the
gateways that are saturated. For an alert, Prometheus reads the same figures on `/metrics`, on the status port of the
gateway:

| Metric | Meaning |
| --- | --- |
| `soaig_worker_cpu_ratio` | Share of one CPU that the worker uses |
| `soaig_worker_event_loop_lag_seconds` | Time that a request waits for the worker, on average |
| `soaig_worker_saturated` | 1 after a minute at 90% of a CPU, or with 10 ms of wait on average, or when the worker is stuck |
| `soaig_node_connections_active`, `soaig_node_connections_limit` | Connections of the clients, and what the workers can hold |

When a gateway is saturated, set more workers with `SOAIG_WORKERS` if CPUs are free, or add a gateway. A gateway is also
saturated when clients hold 40% of the connections: each request to a service takes a second one, so clients are refused before
they hold half of them.

If you limit the container to a part of a CPU, such as 0.8 for one worker, look at the figures: the warning may not come.

## Update

The [portal](portal.md) announces a new version of Soaig, with a link to its release notes. For this, the control plane asks
GitHub for the last release when it starts, then once a day. The request says nothing of your installation, not even its
version. `SOAIG_UPDATE_CHECK=off` on the control plane turns this off. Without access to the Internet, Soaig works the same
and announces nothing. A development version or a pre-release does not look for a newer one.

1. Save the database, for example with `pg_dump`: going back to an older version is not supported once its schema has
   changed.
2. Start the new version of the control plane. It updates the schema by itself. If that fails, nothing changes and it does
   not start.
3. Start the new version of the gateways. The others keep serving meanwhile. The
   [portal](portal.md#follow-the-traffic) shows the ones that remain.
4. Use the new plugins and settings once every gateway runs the new version. An older gateway refuses a configuration
   that contains them, and keeps the previous one.

!!! warning "From 0.11.0 to 0.12.0"
    - The image of the gateway only has 14 plugins. If you use another one, such as `waf`, `oidc` or `llm-proxy`,
      [install it before you update](marketplace.md#install-the-plugins-that-an-update-takes-away): without it, a new gateway has no
      configuration and answers 503.
    - A gateway [without control plane](deployment.md#without-control-plane) needs these plugins in `/etc/soaig/plugins`, and their names in
      `SOAIG_PLUGINS`.
    - The images are now on `ghcr.io/soaig-org`. If you follow `latest` on Docker Hub, you stay in 0.11.0 until you change their name.
    - Update every gateway before you revoke a [client certificate](#mutual-tls): an older one keeps its configuration and still accepts it.
    - `cors`, `acl` and `key-auth` have a new usual priority: 2010, 955 and 998. If you gave another plugin a `priority` between their old
      number and the new one, check the [order](plugins/order.md#change-the-order).
    - To go back to 0.11.0, restore the database that you saved before the update. Do not do it once Soaig refuses revoked certificates: 0.11.0
      would accept them again.

!!! warning "From 0.10.0 to 0.11.0"
    - Wait until every gateway runs 0.11.0 before you use [mutual TLS](#mutual-tls) or one of the new plugins: `request-validator`,
      `webhook-signature`, `tool-acl` and `secret-mask`. An older gateway refuses a configuration that contains them, and keeps the previous
      one: a workspace that asks for certificates stays open to every client there.
    - Never put a control plane 0.10.0 back, nor run one next to a 0.11.0, while a workspace asks for certificates: it does not know this
      setting, and the workspace would accept every client.
    - [`cors`](plugins/traffic.md#cors) alone decides on the origins: it replaces `Access-Control-Allow-Origin` and
      `Access-Control-Allow-Credentials` of your service. If you relied on them, write your origins and `credentials` in the plugin.
    - `rate-limiting` and `token-budget` count an IPv6 client without a consumer with its whole /64 network, no longer by its address.
    - If you build your own image from the one of the gateway, it no longer holds `luajit`, nor the NGINX modules `image_filter`, `xslt_filter`
      and `geoip` with their libraries. The plugin `geoip` does not change.
    - If you installed `llm-proxy`, `fluent-bit`, `agent-guard`, `token-budget` or `upstream-auth` from the [marketplace](marketplace.md), they
      replace the fixed ones of the image. Update them there, or uninstall them once every gateway runs 0.11.0.
    - To go back to 0.10.0, restore the database that you saved before the update.

!!! warning "From 0.9.0 to 0.10.0"
    - If you use the [Kubernetes Ingress](kubernetes-ingress.md), go straight to 0.11.0: with 0.10.0, its controller may [fail to reach the
      control plane](https://github.com/soaig-org/soaig-core/issues/243).
    - Wait until every gateway runs 0.10.0 before you use [`redirect`](plugins/traffic.md#redirect): an older gateway refuses a configuration
      that contains it, and keeps the previous one.
    - Wait too before you use `schemes` on a route, or `headers.add` in `request-transformer`: an older gateway ignores them. A route made for
      HTTPS only also answers in HTTP there.
    - Do not [change the signing key](deployment.md#change-the-signing-key) before that either: an older gateway refuses what the new key signs.
    - To go back to 0.9.0, restore the database that you saved before the update.

!!! warning "From 0.8.0 to 0.9.0"
    - Wait until every gateway runs 0.9.0 before you use `oidc`, `siem`, `semantic-cache`, or the new options of `http-log` and `pricing`.
      An older gateway counts the calls but not the tokens, and does not stop a user over their own budget.
    - Before you use [your own plugin](marketplace.md#try-your-own-plugin), add `uploaded` to the `SOAIG_PLUGINS` of the gateways that serve
      it. Without it, a gateway refuses the whole configuration of its routes and keeps the previous one.
    - If you installed `pricing`, `token-budget` or `llm-proxy` from the [marketplace](marketplace.md), update them once the gateways run
      0.9.0. An installed plugin replaces the one of the image, even when it is older.
    - Save the folder of the control plane with its database: it holds the keys of the installation. If it is empty while the database was
      already used, the control plane does not start.
    - Keep the port 8005 on your private network. When the control plane holds `ca.key`, a client without a certificate can open a
      connection there. It can only ask to join, with a token.
    - To go back to 0.8.0, restore the database that you saved before the update.

!!! warning "From 0.7.0 to 0.8.0"
    - Run [`soaigctl certs`](deployment.md#with-files-instead-of-tokens) again for the control plane, with the same options as before, then copy
      its folder and restart it. This adds `ca.key`, which renews the certificates of the gateways, and `encryption.key`, which protects the
      private keys of the workspaces. Keep a copy of both files, and protect their folder: whoever reads it can create gateways.
    - Wait until every gateway runs 0.8.0 before you write a rule of the WAF with [several
      conditions](plugins/security.md#combine-several-conditions): an older one cannot inspect the routes that use it.
    - Wait too before you use `path_type: exact` or the [Kubernetes Ingress](kubernetes-ingress.md): an older gateway reads an exact path as
      a prefix.
    - If you installed `response-cache`, `llm-cache` or `waf` from the [marketplace](marketplace.md), update them once the gateways run
      0.8.0. An installed plugin replaces the one of the image, even when it is older.
    - `SOAIG_PUBLIC_URL` is now checked even without an identity provider. The control plane does not start with an address in `http://`,
      unless it is a local one.
    - A gateway does not start with a `geoip` older than 0.3.0 in `/etc/soaig/plugins`: remove it, or update it first.
    - If you wrote a plugin that calls `soaig.request.country()`, it only receives a country on the routes that use `geoip`.
      `soaig.traffic.count_country` no longer exists.
    - To go back to 0.7.0, restore the database that you saved before the update.

!!! warning "From 0.6.0 to 0.7.0"
    - Wait until every gateway runs 0.7.0 before you give a `budget` to an API.
    - Wait too before you install, from the [marketplace](marketplace.md), a version of a plugin that asks for Soaig 0.7.0,
      such as the ones of `waf`, `data-mapper` and `pricing`. A gateway that still runs 0.6.0 refuses it, and refuses every new
      configuration until you update it.
    - In `llm-proxy`, `fallbacks` is deprecated. It works until version 1.0: [move to `providers`](ai-gateway.md#when-a-provider-fails)
      when you can.
    - If you wrote a plugin that calls `soaig.start_engine`, update it: this function changed.
    - Before you go back to 0.6.0, replace every role `none`: the older control plane takes it for a right to read. Then restore the
      database that you saved before the update.

!!! warning "From 0.5.0 to 0.6.0"
    - If you use the plugin `waf`, update your gateways: its engine now takes a bounded amount of memory, whatever the number of
      connections.
    - Wait until every gateway runs 0.6.0 before you turn on the mode [under attack](plugins/security.md#under-attack).
    - The access log is written by blocks: a line comes up to a second after its request.
    - Wait too before you [install a plugin](marketplace.md): an older gateway refuses a configuration that uses it.
    - If you set `SOAIG_PLUGINS` yourself, add `installed` to accept the plugins of the marketplace: the default is now
      `bundled,installed`.
    - A plugin of `/etc/soaig/plugins` with the name of a plugin of the image now replaces it. Before, the gateway did not start.
    - Each answer in progress takes about 14 KB more in the gateway, which relays the large ones faster.
    - A date in a declarative file, such as `anthropic-version: 2023-06-01`, now stays the text that you wrote. Correct by hand a value
      that was already changed.
    - To go back to 0.5.0, restore the database that you saved before the update.

!!! warning "From 0.4.0 to 0.5.0"
    - Wait until every gateway runs 0.5.0 before you add a new plugin, `fallbacks`, or an `llm-proxy` with
      `paths`. Wait too before you turn a service or a
      route off, or change the order of the plugins: an older gateway ignores these two settings. It also ignores
      `include` of `fluent-bit`, and sends everything.
    - The gateway refuses the old ciphers of TLS 1.2 by default (CBC, or without forward secrecy). If an old client needs one
      with forward secrecy, [list the ciphers](#versions-and-ciphers-of-tls).
    - Behind a load balancer of `SOAIG_TRUSTED_PROXIES` that ends HTTPS, your APIs now receive `https` and the port 443.
    - The WAF has a new engine. Its logs name the first field that a rule of OWASP matched, and not the next ones. A multipart body
      whose lines end without a carriage return is now refused.
    - A rule of yours on `REQUEST_BODY` now also sees the text of a JSON or XML body.
    - A rule of yours whose pattern would take too much memory, such as `\pL{0,100}`, is refused at the next change of its
      workspace: shorten it before.
    - A gateway whose certificate expires loses its control plane at once. Its traffic goes on.
    - Update all the control planes together. A control plane in 0.4.0 refuses every change of a workspace that reserves
      hosts and has a route without a host, which 0.5.0 accepts.
    - Compare the connections with 40% of their limit in your own Prometheus rule: a higher threshold never warns.
    - To go back to 0.4.0, restore the database that you saved before the update.

!!! warning "From 0.3.0 to 0.4.0"
    - Wait until every gateway runs 0.4.0 before you add the plugin `waf` or a gRPC service.
    - Your APIs now receive the port that the client called in `X-Forwarded-Port`: 80 or 443 most of the time, instead of
      8000 or 8443.
    - The HTTP port of the gateway also accepts HTTP/2 without TLS, for the gRPC clients.
    - The gateway only relays the header `Upgrade` for WebSocket. A request to change to another protocol goes on without it.
      This makes the gateway safer: update first the ones that receive requests from clients that you do not trust.
    - A script that creates workspaces must only send known fields: the Admin API refuses the others.

## All the settings

The page [Settings](settings.md) lists every variable of the gateway and of the control plane.
