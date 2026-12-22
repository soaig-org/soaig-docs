---
title: "Run the gateway in production: TLS, health"
description: "Operate Soaig: health checks, HTTPS certificates by host, quotas shared between gateways, load balancers and settings."
---

# Operating Soaig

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

## HTTPS

| Variable | What it gives |
| --- | --- |
| `SOAIG_TLS_CERTIFICATE`, `SOAIG_TLS_KEY` | Files of the default certificate. They open port 8443 |
| `SOAIG_CERTIFICATES_DIR` | Folder of the certificates by host: `<name>/tls.crt` and `<name>/tls.key` |

Replace a file to renew a certificate: the gateway applies it within 10 seconds, without restart. Obtaining
certificates automatically (ACME) is not available yet.

## Quotas shared between gateways

By default, each gateway counts on its own. To count together:

1. Set `SOAIG_REDIS_URL` on every gateway, with the address of a Redis or a Valkey, such as
   `rediss://user:password@redis:6379/0`. Redis Cluster is not supported yet.
2. Set `shared: true` on the [rate-limiting](plugins.md#rate-limiting) plugin.

The gateways synchronize in the background, so a limit can be passed by the requests of a quarter of a
second. If Redis stops, the traffic goes on and each gateway counts alone.

## Behind a load balancer

Set `SOAIG_TRUSTED_PROXIES` to the addresses of your load balancers, such as `10.0.0.0/8`. The gateway then
reads the address of the client in `X-Forwarded-For`. It ignores this header from anyone else.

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
saturated when clients hold half of the connections, because each request to a service takes a second one.

If you limit the container to a part of a CPU, such as 0.8 for one worker, look at the figures: the warning may not come.

## Update

1. Save the database, for example with `pg_dump`: going back to an older version is not supported once its schema has
   changed.
2. Start the new version of the control plane. It updates the schema by itself. If that fails, nothing changes and it does
   not start.
3. Start the new version of the gateways. The others keep serving meanwhile.
4. Use the new plugins and settings once every gateway runs the new version. An older gateway refuses a configuration
   that contains them, and keeps the previous one.

!!! warning "From 0.2.0 to 0.3.0"
    The gateway now also tries again after a 502, 503 or 504: a service that fails can receive a `GET` up to 3 times. Set
    `retries: 0` on a service or a route to turn it off. Bodies up to 1 MB now stay in memory, so the gateway can use
    more of it.

## All the settings

The variables of the gateway and of the control plane are listed in the
[README of soaig-core](https://github.com/soaig-org/soaig-core#settings).

!!! warning "Two ports to keep private"
    The Admin API and the portal (8001) and the status port of the gateway (8100) must not be reachable from the internet.
