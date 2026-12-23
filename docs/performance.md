---
title: "API gateway benchmark: Soaig compared with Kong"
description: "Soaig 0.3.0 and Kong 3.9 on the same machine: throughput, latency, conditions, limits and the commands to run the test again."
---

# Performance and stability

On the same machine, with the same configuration, Soaig 0.3.0 serves more requests than Kong 3.9 in the four
scenarios measured. The conditions and the limits of this test are below: read them with the numbers.

## Compared with Kong

<!-- diagram: performance -->

| Scenario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 76,515 | 58,094 | 132% | 1.2 ms | 2.5 ms |
| 100 routes | 74,663 | 57,039 | 131% | 1.3 ms | 2.5 ms |
| 100 routes, rate limiting | 66,484 | 20,317 | 327% | 1.4 ms | 10.4 ms |
| 100 routes, rate limiting, API key | 60,204 | 18,816 | 320% | 1.6 ms | 12.5 ms |

Median of 3 rounds of 20 seconds, in the night of December 22 to 23, 2026. No error on either side. Between the slowest and the
fastest round, Soaig varied by 2 to 7%, and Kong by 2 to 16%: small gaps mean nothing.

### On four CPUs

The same test, with 4 workers and 256 connections, in 3 rounds of 15 seconds:

| Scenario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 149,689 | 119,306 | 125% | 2.5 ms | 3.8 ms |
| 100 routes | 145,368 | 117,465 | 124% | 2.5 ms | 3.9 ms |
| 100 routes, rate limiting | 134,220 | 59,625 | 225% | 2.9 ms | 14.7 ms |
| 100 routes, rate limiting, API key | 128,849 | 54,094 | 238% | 3.0 ms | 16.0 ms |

!!! note "250 timeouts in one round"
    The third round of Soaig with rate limiting and an API key counted 250 timeouts in 1.92 million requests (0.013%). A timeout
    means more than 2 seconds, but the slowest answer of this round took 6.1 ms, and the gateway logged no error. We think that
    the load generator was wrong: when the clock of the machine steps back, it counts timeouts that did not happen. We
    reproduced this without a gateway, but we did not see the clock move during this round: it is very likely, not proven. The
    251 errors published for 0.2.0 look the same. Kong had no error.

### Compared with Soaig 0.2.0

Soaig 0.3.0 is a little slower than 0.2.0, on one CPU:

| Scenario | 0.2.0, req/s | 0.3.0, req/s | Gap |
| --- | --- | --- | --- |
| 1 route | 77,787 | 72,412 | -7% |
| 100 routes | 76,344 | 73,564 | -4% |
| 100 routes, rate limiting | 67,038 | 65,094 | -3% |
| 100 routes, rate limiting, API key | 61,292 | 60,621 | -1% |

The gap is close to the variation between two rounds. But 0.2.0 stays ahead when it runs first: by 2% with 1 route, and by 5%
with 100 routes, the two scenarios that we ran again. We did not measure the cause.

### Conditions

| Item | Value |
| --- | --- |
| Machine | Mac mini, Apple M5 Pro with 15 cores, 24 GB of memory, macOS 27.2.1 |
| Docker | Docker Desktop 4.102.0, virtual machine with 15 CPUs and 8.3 GB, Linux arm64 |
| Gateways | Soaig 0.3.0 and Kong 3.9.5, from their images on Docker Hub, one after the other |
| One CPU | One CPU and one worker for the gateway, one CPU for the test API, two for the load generator, 64 connections |
| Four CPUs | Four CPUs and four workers for the gateway, four CPUs for the test API, seven for the load generator, 256 connections |
| Load | wrk 4.1.0, `GET` requests over HTTP with a tiny JSON answer |
| Soaig settings | Declarative file, access logs off, quota counted on the node |
| Kong settings | Declarative file, access logs off, `policy: local` for the quota, the rest by default |

Between the steps of the test, the processor of the Mac was idle at 81 to 99%.

### What these numbers do not say

- **Read the ratio, not the throughput.** Docker runs in a virtual machine on this Mac, and the load generator
  shares the computer with the gateways. A server gives other numbers.
- **The gap with rate limiting is about one plugin of Kong, in one mode.** It does not say that Soaig is three times
  faster in general: without a plugin, the gap is about a third on one CPU, and a quarter on four.
- Kong was not tuned. An expert may get more from it.
- HTTPS, large bodies, slow APIs, amd64, long runs, and the LLM and MCP plugins are not measured.
- We wrote Soaig and this benchmark. Run it yourself, and
  [tell us](https://github.com/soaig-org/soaig-core/issues) if a setting is unfair to Kong.

### Run it yourself

Docker is the only requirement. The [scripts](https://github.com/soaig-org/soaig-core/tree/main/bench) write the
configuration of both gateways:

```bash
git clone --branch v0.3.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/bench.Dockerfile -t soaig-bench .
SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.3.0 bench/run.sh 20 3
```

For four CPUs, on a machine that has 15:

```bash
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 CONNECTIONS=256 \
  SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.3.0 bench/run.sh 15 3
```

## The plugin waf

The [WAF](plugins.md#waf) reads each request with hundreds of rules, which takes computing time. On one CPU, for one request at a
time:

| Request | Without WAF, median | With WAF, median | Added |
| --- | --- | --- | --- |
| `GET`, two parameters | 0.07 ms | 0.34 ms | 0.3 ms |
| `POST`, 1 JSON object, 95 bytes | 0.07 ms | 0.64 ms | 0.6 ms |
| `POST`, 10 JSON objects, 942 bytes | 0.07 ms | 3.43 ms | 3.4 ms |

What counts is how many values there are to inspect. With 64 connections, the processor of the gateway is the limit.
In requests per second:

| Request | 1 CPU, without | 1 CPU, with | 4 CPUs, without | 4 CPUs, with |
| --- | --- | --- | --- | --- |
| `GET`, two parameters | 70,724 | 3,098 | 247,995 | 10,479 |
| `POST`, 1 JSON object, 95 bytes | 69,310 | 1,408 | 247,691 | 4,653 |
| `POST`, 10 JSON objects, 942 bytes | 65,964 | 246 | 241,015 | 950 |

So turn it on for the routes that need it, and give the gateway more CPUs. A route without the plugin does not go through the
engine.

Median of 3 rounds of 15 seconds, in the night of December 22 to 23, 2026, on the same machine as above, with the plugin in the mode
`block` and its other settings by default. The gateway was built from the
[commit 897628a](https://github.com/soaig-org/soaig-core/commit/897628ae2ef2165ca9b00d49f15d3c95d0e05d9c), before the release of
0.4.0. Four CPUs means four workers. One request failed, without the plugin, in one of the 72 rounds: we do not know why, and it did
not come back when we ran this case again. Attacks and large bodies are not measured.

To run it yourself, in a copy of soaig-core at this commit:

```bash
docker build -f docker/gateway.Dockerfile -t soaig-gateway .
docker build -f docker/bench.Dockerfile -t soaig-bench .
bench/waf.sh 15 3
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-5 LOAD_CPUS=6-7 WORKERS=4 bench/waf.sh 15 3
```

## Endurance

With nine plugins, quotas shared in Valkey and a new configuration about every 3 seconds, Soaig served 18 million
requests in 10 minutes, without an error.

| Measure | Result |
| --- | --- |
| Throughput, 2 workers | 30,807 requests per second |
| Latency | 1.0 ms at the median, 6.0 ms at p99 |
| Changes of configuration | 189 |
| Memory of the workers | 184 MB early in the test, 192 MB at the end |

- At this load, `http-log` and `fluent-bit` could not send everything: log entries were lost. The requests were not
  affected.
- With the same test, 0.2.0 served as many requests, with about 25 MB less memory.
- The memory grew mostly in the first 100 seconds. Ten minutes are too short to rule out a slow leak. Longer tests will follow.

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

- At least 90% of the throughput of Kong from v0.1, on the same scenarios and the same machine.
- A change that costs more than 5% of throughput or of p99 latency is not merged.

## What makes it possible

The control plane prepares everything it can in advance. On the request path, the gateway only reads
tables in memory. Quotas are counted locally and synchronized in the background, and logs leave in
batches after the response.
