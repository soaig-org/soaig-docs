---
title: "Size your gateways: a calculator"
description: "How many Soaig gateways, CPUs and how much memory for your traffic: a calculator based on our measurements, with its formula and limits."
---

# Size your infrastructure

Give your traffic, and the calculator estimates the gateways that you need. It uses our own measurements, listed
[below](#the-measurements). **It is an estimate, not a promise**: test with your own traffic.

<!-- diagram: sizing -->

Set `SOAIG_WORKERS` to the number of CPUs of the gateway when its container has a limit.

## Three values to choose with care

- **Speed of a CPU.** We measured on an Apple M5 Pro, and never on a common server or a cloud CPU. The 50% is a cautious guess, not a
  measurement. To replace it, [run the same test](performance.md#run-it-yourself) on your server, take its result for Soaig with 100 routes
  and no plugin, and divide it by <!-- abaques: reference -->.
- **Highest use of the CPUs.** At 90%, a worker is [saturated](operations.md#watch-the-load) and requests wait. 60% leaves room for a
  peak that you did not expect.
- **Peak.** The traffic of a day is not flat. Look at your own graphs: ten times the average is only a starting point.

## With HTTPS

The encryption itself costs little. What costs is to open a connection: the handshake takes many times the work of a request. On one
CPU, our gateway served <!-- abaques: tls-keep-alive --> requests per second when the clients kept their connections,
and <!-- abaques: tls-new-connection --> when each request opened a new one.

- **Let the clients keep their connections.** Browsers do. Look at your scripts and at your load balancer.
- **Prefer an ECDSA certificate.** We measured with P-256, in TLS 1.3 and without resuming a session. With an RSA certificate of 2048 bits, the
  gateway opened about three times fewer connections: count three times more CPUs for the new connections.
- **A post-quantum key exchange costs a little more.** With X25519MLKEM768 instead of X25519, the gateway opened 9% fewer connections on one CPU
  and 13% fewer on four. Many recent clients ask for it.

## How it is computed

1. The CPU time of one request is the number of CPUs of the test, divided by the requests per second that it reached.
2. The WAF adds its own time, for the share of the requests that it inspects.
   When the gateway does HTTPS, the encryption and the new connections add theirs.
3. This time, multiplied by the requests per second at peak and divided by the speed of your CPUs, gives the CPUs that are busy.
4. They are shared between gateways that stay under the highest use, then the spare ones are added.
5. The memory is twice the highest peak that we measured with 5,000 connections and as many CPUs or fewer, rounded up to 256 MB.
   With the WAF, this needs version 0.6.0 or later: the engine of 0.5.0 takes much more memory.

For a gateway with 2 CPUs and no measurement for it, we take the one with 4 CPUs: each CPU did less work there, so the estimate is on the safe side.
The nine plugins were only measured with two workers.

## The other parts

| Part | What makes it grow |
| --- | --- |
| Control plane | The gateways and the changes of configuration. Your requests never go through it |
| PostgreSQL | The reports of the gateways, the configuration, the users and the audit log. The gateways never read it |
| Redis or Valkey, for [shared quotas](operations.md#quotas-shared-between-gateways) | The counters and the gateways. They exchange totals in the background, not each request |

The calculator only counts the gateways. We have not measured what Redis or Valkey needs.

### How many gateways for one control plane

One control plane served **9,000 simulated gateways** in our test, without an error. This is an order of magnitude, not a guarantee: we did not
look for the limit. The services are the active ones of each gateway.

| Gateways | Services | Control plane CPUs | Its memory | PostgreSQL CPUs |
| --- | --- | --- | --- | --- |
| 1,000 | 20 | 0.12 | 0.2 GB | 0.17 |
| 5,000 | 20 | 0.40 | 0.8 GB | 0.55 |
| 9,000 | 20 | 0.63 | 1.5 to 1.9 GB | 0.91 |
| 1,000 | 500 | 0.38 | 0.8 GB | 0.94 |

- **The portal slows down first.** What the map of the infrastructure reads took 1.1 seconds with 9,000 gateways, and 3.4 seconds with 1,000
  gateways of 500 active services.
- **PostgreSQL works more than the control plane**, because it saves each report. A longer [`SOAIG_REPORT_PERIOD`](settings.md) spares it.

Measured on December 30, 2026, on the code that prepares version 0.12.0, with a report every 5 seconds. The control plane, PostgreSQL and the
simulated gateways shared one virtual machine with 4 CPUs, and the configuration was tiny. Each line is one test of 12 seconds. We tried
neither a real network, nor a large configuration, nor a restart of the control plane under this load.

## What it does not know

- **Large bodies and slow APIs.** Our test API sends a tiny answer at once. The size of the answers only gives the network that you
  need: it does not change the number of CPUs.
- **Connections that stay open**, such as WebSocket or the answers of an LLM. Watch the memory and the connections.
- **The WAF on short JSON bodies since 0.6.0.** The figure for one JSON object comes from this version. The one for ten objects was measured on
  [0.10.0](performance.md#version-0100-next-to-090).
- **The other plugins**, the AI ones included. `jwt`, `pricing`, `geoip` and `data-mapper` are measured below, but not in the calculation: the
  cost of `data-mapper` depends on your filters. The test with nine plugins was not made to find the limit of the gateway: it may do better.
- **The WAF on attacks and large bodies.** Its cost depends on the number of values to inspect.

Then [watch the load of the workers](operations.md#watch-the-load): it tells you when to add a gateway.

## The measurements

The calculator reads them in [one file](https://github.com/soaig-org/soaig-docs/blob/main/data/abaques.json), which
each performance test completes. For each case, the last test counts. The throughput comes from the [Mac of our tests](performance.md#conditions).
The nine plugins are `correlation-id`, `prometheus`, `key-auth`, `rate-limiting`, `request-transformer`, `response-transformer`, `http-log`, `fluent-bit` and `opentelemetry`.

### Throughput

<!-- abaques: throughput -->

With one connection per request, the p99 starts when the request is sent. The client also waits for the connection and the handshake,
which are not in this number.

### Memory

Measured on a virtual machine in the cloud with 4 CPUs, with 100 routes and 5,000 connections: the peak of the container during 40 seconds at full load.
Some requests failed there, because the load was above what this machine can serve.

<!-- abaques: memory -->
