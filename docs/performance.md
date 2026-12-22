---
title: "API gateway benchmark: Soaig compared with Kong"
description: "Soaig 0.2.0 and Kong 3.9 on the same machine: throughput, latency, conditions, limits and the commands to run the test again."
---

# Performance and stability

On the same machine, with the same configuration, Soaig 0.2.0 serves more requests than Kong 3.9 in the four
scenarios measured. The conditions and the limits of this test are below: read them with the numbers.

## Compared with Kong

<!-- diagram: performance -->

| Scenario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 75,906 | 56,196 | 135% | 2.3 ms | 2.8 ms |
| 100 routes | 74,802 | 56,377 | 133% | 1.2 ms | 2.5 ms |
| 100 routes, rate limiting | 65,958 | 21,361 | 309% | 1.5 ms | 11.2 ms |
| 100 routes, rate limiting, API key | 61,703 | 18,261 | 338% | 1.5 ms | 12.8 ms |

Median of 3 rounds of 20 seconds on December 22, 2026. No error on either side. Between the slowest and the
fastest round, Soaig varied by 2 to 6%, and Kong by 2 to 25%: small gaps mean nothing.

### On four CPUs

The same test, with 4 workers and 256 connections, in 3 rounds of 15 seconds:

| Scenario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 152,520 | 121,356 | 126% | 2.7 ms | 3.7 ms |
| 100 routes | 150,273 | 118,231 | 127% | 2.4 ms | 4.0 ms |
| 100 routes, rate limiting | 137,525 | 61,385 | 224% | 2.7 ms | 14.0 ms |
| 100 routes, rate limiting, API key | 132,157 | 55,303 | 239% | 2.9 ms | 15.0 ms |

!!! warning "251 errors that we cannot explain"
    One round of Soaig, with rate limiting, had 251 errors in about 2.06 million requests (0.012%). The benchmark did not
    record their kind, so we do not know the cause. The same scenario, run 14 more times, gave no error in about 33 million
    requests. Kong had no error.

### Conditions

| Item | Value |
| --- | --- |
| Machine | Mac mini, Apple M5 Pro with 15 cores, 24 GB of memory, macOS 27.2.1 |
| Docker | Docker Desktop 4.102.0, virtual machine with 15 CPUs and 8.3 GB, Linux arm64 |
| Gateways | Soaig 0.2.0 and Kong 3.9.5, from their images on Docker Hub, one after the other |
| One CPU | One CPU and one worker for the gateway, one CPU for the test API, two for the load generator, 64 connections |
| Four CPUs | Four CPUs and four workers for the gateway, four CPUs for the test API, seven for the load generator, 256 connections |
| Load | wrk 4.1.0, `GET` requests over HTTP with a tiny JSON answer |
| Soaig settings | Declarative file, access logs off, quota counted on the node |
| Kong settings | Declarative file, access logs off, `policy: local` for the quota, the rest by default |

Between the steps of the test, the processor of the Mac was idle at about 93%.

### What these numbers do not say

- **Read the ratio, not the throughput.** Docker runs in a virtual machine on this Mac, and the load generator
  shares the computer with the gateways. A server gives other numbers.
- **The gap with rate limiting is about one plugin of Kong, in one mode.** It does not say that Soaig is three times
  faster in general: without a plugin, the gap is about a third on one CPU, and a quarter on four.
- Kong was not tuned. An expert may get more from it.
- HTTPS, large bodies, slow APIs, amd64 and long runs are not measured.
- We wrote Soaig and this benchmark. Run it yourself, and
  [tell us](https://github.com/soaig-org/soaig-core/issues) if a setting is unfair to Kong.

### Run it yourself

Docker is the only requirement. The [scripts](https://github.com/soaig-org/soaig-core/tree/main/bench) write the
configuration of both gateways:

```bash
git clone --branch v0.2.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/bench.Dockerfile -t soaig-bench .
SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.2.0 bench/run.sh 20 3
```

For four CPUs, on a machine that has 15:

```bash
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 CONNECTIONS=256 \
  SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.2.0 bench/run.sh 15 3
```

## Endurance

With nine plugins, quotas shared in Valkey and a new configuration about every 3 seconds, Soaig served 18 million
requests in 10 minutes, without an error.

| Measure | Result |
| --- | --- |
| Throughput, 2 workers | 30,361 requests per second |
| Latency | 1.0 ms at the median, 6.4 ms at p99 |
| Changes of configuration | 189 |
| Memory of the workers | 163 MB early in the test, 166 MB at the end |

- At this load, `http-log` and `fluent-bit` could not send everything: log entries were lost. The requests were not
  affected.
- These numbers do not compare with the ones of 0.1.0: the test now includes `fluent-bit`.
- Ten minutes are too short to rule out a slow leak. Longer tests will follow.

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
