---
title: "API gateway benchmark: Soaig compared with Kong"
description: "Soaig 0.1.0 and Kong 3.9 on the same machine: throughput, latency, conditions, limits and the commands to run the test again."
---

# Performance and stability

On the same machine, with the same configuration, Soaig 0.1.0 serves more requests than Kong 3.9 in the four
scenarios measured. The conditions and the limits of this test are below: read them with the numbers.

## Compared with Kong

<!-- diagram: performance -->

| Scenario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 70,377 | 52,335 | 134% | 2.0 ms | 2.9 ms |
| 100 routes | 74,005 | 53,878 | 137% | 1.7 ms | 2.9 ms |
| 100 routes, rate limiting | 69,864 | 19,787 | 353% | 1.6 ms | 11.9 ms |
| 100 routes, rate limiting, API key | 61,773 | 17,700 | 349% | 1.8 ms | 13.2 ms |

Median of 3 rounds of 15 seconds on December 22, 2026. No error on either side. Between the slowest and the
fastest round, Soaig varied by 4 to 8%, and Kong by 9 to 28%: small gaps mean nothing.

### Conditions

| Item | Value |
| --- | --- |
| Machine | Mac mini, Apple M5 Pro with 15 cores, 24 GB of memory, macOS 27.2.1 |
| Docker | Docker Desktop 4.102.0, virtual machine with 15 CPUs and 8.3 GB, Linux arm64 |
| Gateways | Soaig 0.1.0 and Kong 3.9.5, from their images on Docker Hub, one after the other |
| CPUs | One CPU and one worker for the gateway, one CPU for the test API, two for the load generator |
| Load | wrk 4.1.0, 64 connections, `GET` requests over HTTP with a tiny JSON answer |
| Soaig settings | Declarative file, access logs off, quota counted on the node |
| Kong settings | Declarative file, access logs off, `policy: local` for the quota, the rest by default |

The gateway used about 98% of its CPU, and the test API and the load generator had some left: the gateway was
the limit. The other programs of the Mac were open but not measured.

### What these numbers do not say

- **Read the ratio, not the throughput.** Docker runs in a virtual machine on this Mac, and the load generator
  shares the computer with the gateways. A server gives other numbers.
- **The gap with rate limiting is about one plugin of Kong, in one mode.** It does not say that Soaig is three times
  faster in general: without a plugin, the gap is about a third.
- Kong was not tuned. An expert may get more from it.
- HTTPS, large bodies, slow APIs, amd64 and long runs are not measured.
- We wrote Soaig and this benchmark. Run it yourself, and
  [tell us](https://github.com/soaig-org/soaig-core/issues) if a setting is unfair to Kong.

### Run it yourself

Docker is the only requirement. The [scripts](https://github.com/soaig-org/soaig-core/tree/main/bench) write the
configuration of both gateways:

```bash
git clone --branch v0.1.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/bench.Dockerfile -t soaig-bench .
SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.1.0 bench/run.sh 15 3
```

## Endurance

With eight plugins, quotas shared in Valkey and a new configuration about every 3 seconds, Soaig served 5.3 million
requests in 2 minutes, without an error.

| Measure | Result |
| --- | --- |
| Throughput, 2 workers | 44,233 requests per second |
| Latency | 0.6 ms at the median, 4.3 ms at p99 |
| Changes of configuration | 37 |
| Memory of the workers | 107 MB at the start, 110 MB at the end |

Two minutes are too short to rule out a slow leak. Longer tests will follow.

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
