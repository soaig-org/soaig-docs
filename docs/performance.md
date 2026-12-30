---
title: "API gateway performance: throughput and latency"
description: "How many requests Soaig 0.12.0 serves on one and four CPUs, with and without HTTPS, its latency, the cost of its WAF, and the commands to run the test again."
---

# Performance and stability

On one CPU, Soaig 0.12.0 serves about 71,000 requests per second without a plugin, and 57,000 with a quota and an API key. The
conditions and the limits of this test are below: read them with the numbers.
The [WAF](#the-impact-of-the-waf) has its own part.

This page gives the last version measured. When a number comes from an older one, the text says which. What each version changed is in the
[changelog](changelog.md).

The calculator of [Size your infrastructure](sizing.md) turns these numbers into gateways, CPUs and memory for your traffic.

## Throughput and latency

<!-- diagram: performance -->

| Case | 1 CPU, req/s | 1 CPU, p99 | 4 CPUs, req/s | 4 CPUs, p99 |
| --- | --- | --- | --- | --- |
| Tiny answer, over HTTP | 71,675 | 1.4 ms | 145,595 | 2.5 ms |
| Access log on | 58,697 | 1.6 ms | 126,856 | 3.1 ms |
| Quota | 64,027 | 1.5 ms | 132,264 | 2.9 ms |
| Quota and API key | 57,610 | 1.6 ms | 125,714 | 3.2 ms |
| `jwt`, the same token each time | 47,790 | 2.0 ms | 117,643 | 3.3 ms |
| `pricing` with a budget | 62,681 | 1.5 ms | 132,023 | - |
| `waf`, `GET` | 13,715 | 6.4 ms | 54,022 | 9.9 ms |
| `waf`, `POST` with 10 objects | 3,234 | 25 ms | 12,094 | 23 ms |
| Answers of 64 KB | 31,412 | 2.9 ms | 86,178 | 4.0 ms |
| Answers of 1 MB | 2,280 | 41 ms | 9,786 | 85 ms |

The p99 of `pricing` on four CPUs is being measured again. Median of 3 to 7 rounds of 10 seconds, on December 30, 2026. No error. On one CPU, the same case can change by almost 10% from one
round to the next: small gaps mean nothing.

Next to 0.11.0, in the same rounds, no case is slower. Without a plugin, 0.12.0 serves 16% more requests on one CPU and 6% more on four. It
pays for this with memory: the peak of the gateway is 9 to 14 MB higher on one CPU, and 10 to 43 MB higher on four.

## With HTTPS

100 routes without a plugin. Encryption costs little. Opening a connection costs a lot. Mutual TLS also checks the
[certificate of the client](operations.md#mutual-tls). Requests per second:

| Connections | CPUs | HTTPS | HTTPS, p99 | Mutual TLS | Mutual TLS, p99 |
| --- | --- | --- | --- | --- | --- |
| Kept | 1 | 60,040 | 1.6 ms | 58,846 (-2%) | 1.6 ms |
| Kept | 4 | 131,519 | 2.8 ms | 130,438 (-1%) | 2.7 ms |
| A new one for each request | 1 | 5,432 | 12 ms | 3,534 (-35%) | 18 ms |
| A new one for each request | 4 | 18,381 | 25 ms | 12,413 (-32%) | 44 ms |

- **On connections that stay open**, HTTPS takes about 16% of the throughput of HTTP on one CPU, and 10% on four.
- **With a new connection for each request**, the gateway serves 8 to 13 times fewer requests. Let your clients keep their connections.
- **Mutual TLS** is checked when the connection opens. It costs little to the clients that keep their connections, and about a third of the
  throughput to the others.
- **Towards your services**, the same rule holds. On one CPU, the gateway serves 60,061 requests per second when a service called in HTTPS keeps
  its connections, and 3,705 when it closes them after each answer.
- The p99 starts when the request is sent. On a new connection, the client also waits for the handshake, which is not in this number.

Median of 5 rounds of 10 seconds, with ECDSA P-256 certificates, signed directly by the authority. No error. A longer chain or RSA keys cost
more: on 0.4.0, the gateway opened about three times fewer connections with an RSA certificate of 2048 bits.

## Conditions and limits

### Conditions

| Item | Value |
| --- | --- |
| Machine | Mac mini, Apple M5 Pro with 15 cores, 24 GB of memory, macOS 27.2.1 |
| Docker | Docker Desktop 4.102.0, virtual machine with 15 CPUs and 8.3 GB, Linux arm64 |
| Gateway | Soaig 0.12.0, built on the Mac from its source code, for arm64 |
| One CPU | One CPU and one worker for the gateway, two CPUs for the test API, six for the load generator, 64 connections |
| Four CPUs | Four CPUs and four workers for the gateway, four CPUs for the test API, seven for the load generator, 256 connections |
| Load | wrk 4.1.0, about 100 routes, `GET` requests with a tiny JSON answer, except where the case says otherwise |
| Soaig settings | Declarative file, access logs off except on their line, quota counted on the node |

### What these numbers do not say

- **Do not take these numbers as the ones of your server.** Docker runs in a virtual machine on this Mac, and the load generator
  shares the computer with the gateway.
- The answers are tiny and come at once. Your APIs are slower, and they will most often be the limit.
- HTTP/2, slow APIs, amd64, long runs, gRPC, mutual TLS towards a service, and the LLM and MCP plugins are not measured.
- We wrote Soaig and this benchmark. Run it yourself, and
  [tell us](https://github.com/soaig-org/soaig-core/issues) what you find.

### Run it yourself

Docker is the only requirement. The [scripts](https://github.com/soaig-org/soaig-bench) write the
configuration and name the version of Soaig that they measure. They cover the main cases of this page, not all of them.
`run.sh` also measures another gateway, as a reference. With the CPUs of our test, on a machine that has 9:

```bash
git clone https://github.com/soaig-org/soaig-bench
cd soaig-bench
export UPSTREAM_CPUS=1,2 LOAD_CPUS=3-8
./run.sh 10 3
./tls.sh 10 3
```

For four CPUs, on a machine that has 15:

```bash
export GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 CONNECTIONS=256
./run.sh 10 3
./tls.sh 10 3
```

## The impact of the WAF

The [WAF](plugins/security.md#waf) reads each request with hundreds of rules, which takes computing time. It is the most expensive
plugin that we measured: here is the same gateway without it, then with it.

<!-- diagram: performance-waf -->

### At full load

With 64 connections, the processor of the gateway is the limit. On one CPU, with 0.6.0, the last version measured with and without it:

| Request | Without, req/s | With, req/s | Divided by | Without, p99 | With, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET` | 64,580 | 13,669 | 4.7 | 1.46 ms | 6.7 ms |
| `POST`, 1 object | 63,816 | 9,153 | 7.0 | 1.52 ms | 10 ms |
| `POST`, 10 objects | 57,541 | 3,291 | 17.5 | 1.66 ms | 25 ms |

### At low load

With one request at a time, on one CPU, this is what the WAF adds to each request. The p99 above is mostly the time that the
requests wait for a busy processor:

| Request | Without, median | With, median | Without, p99 | With, p99 |
| --- | --- | --- | --- | --- |
| `GET` | 0.08 ms | 0.13 ms | 0.10 ms | 0.19 ms |
| `POST`, 1 object | 0.07 ms | 0.17 ms | 0.11 ms | 0.25 ms |
| `POST`, 10 objects | 0.07 ms | 0.37 ms | 0.11 ms | 0.52 ms |

### What to do with it

- What counts is how many values there are to inspect: a long JSON body costs more than a short one.
- Turn it on for the routes that need it. A route without the plugin does not go through the engine.
- Give the gateway more CPUs.

The engine is in Rust since 0.5.0. On one CPU with 64 connections, it served 4 to 11 times more requests than the one of 0.4.0, on the same
machine a few hours apart.

Median of 3 rounds of 10 seconds, on December 24, 2026, on the same machine as above, with the plugin in the mode
`block` and its other settings by default. No request failed. The full load is measured on a gateway built just before 0.6.0, and the low
load with 0.5.0: at one connection, both take the same time. Attacks and large bodies are not measured.

To run it yourself, with four CPUs in the last line. This script gives one thread to the load generator, where we used two at full load, so
your results will differ:

```bash
git clone https://github.com/soaig-org/soaig-bench
cd soaig-bench
UPSTREAM_CPUS=1,2 LOAD_CPUS=3,4 ./waf.sh 10 3
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 WORKERS=4 ./waf.sh 10 3
```

## The cost of three other plugins

Each one in the last version where it was measured with and without, in rounds of 10 seconds on the same machine:

- **[`pricing`](plugins/traffic.md#cost-budget)** with a budget takes 13% of the throughput with one CPU and 9% with four, with 0.12.0. With
  0.7.0, a budget that refuses calls took 5 to 6% more than the plugin without a budget. The exchange with the control plane is not measured.
- **[`geoip`](plugins/security.md#geoip)** takes about 8% of the throughput with one CPU, with 0.12.0, when it refuses a country and adds
  the one of the client in a header.
- **[`data-mapper`](plugins/transformation.md#data-mapper)** depends on the filter and on the size of the document. Here, with 0.5.0, one filter
  rewrites each object of the request, and another one the answer, on one CPU:

| Request | Without, req/s | With, req/s | Divided by | Without, p99 | With, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET`, answer transformed | 69,739 | 20,496 | 3.4 | 1.3 ms | 5.3 ms |
| `POST`, 1 object | 68,030 | 15,466 | 4.4 | 1.4 ms | 6.2 ms |
| `POST`, 10 objects | 64,094 | 9,271 | 6.9 | 1.4 ms | 9.2 ms |

## Endurance

With 0.12.0, seven plugins, quotas shared in Valkey and a new configuration about every 3 seconds, Soaig served 61 million
requests in 20 minutes, without an error.

| Measure | Result |
| --- | --- |
| Throughput, 2 workers | 51,218 requests per second |
| Latency | 0.6 ms at the median, 1.8 ms at p99 |
| Changes of configuration | 379 |
| Private memory of the workers | 56 MB early in the test, 56 MB at the end |

The memory was stable. Twenty minutes are too short to rule out a slow leak: the test of [each night](quality.md#one-hour-of-load-every-night) lasts
one hour. Do not compare these figures with the ones of 0.11.0, measured with nine plugins.

## Stability goals

These tests are the goal for v1.0. Today, an endurance test of one hour is scheduled every night.

| Test | What is done | What is expected |
| --- | --- | --- |
| Endurance | Constant load for 24 hours, essential plugins enabled | Stable memory and latency, no 5xx caused by the gateway |
| Configuration under load | A new configuration every 5 seconds for one hour | No request lost |
| Overload | Up to 150% of the capacity, then back to normal | No crash, clean refusals, normal latency again in under a minute |
| Long connections | 10,000 streams held for one hour | No stream cut by a change of configuration |
| Failures | Loss of the control plane, of Redis, of an API, of a worker | The traffic goes on |
| Upgrade | From one version to the next, node by node | No error seen by the clients |

## Performance targets

- A change that costs more than 5% of throughput or of p99 latency is not merged.

## What makes it possible

The control plane prepares everything it can in advance. On the request path, the gateway only reads
tables in memory. Quotas are counted locally and synchronized in the background, and logs leave in
batches after the response.
