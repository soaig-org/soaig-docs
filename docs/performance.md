---
title: "API gateway benchmark: Soaig compared with Kong"
description: "Soaig 0.4.0 and Kong 3.9 on the same machine: throughput, latency, conditions, limits and the commands to run the test again."
---

# Performance and stability

On the same machine, with the same configuration, Soaig 0.4.0 serves more requests than Kong 3.9 in the four
scenarios measured. The conditions and the limits of this test are below: read them with the numbers.
The WAF has a high cost, [measured apart](#the-impact-of-the-waf).

## Compared with Kong

<!-- diagram: performance -->

| Scenario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 72,894 | 58,398 | 125% | 1.3 ms | 2.4 ms |
| 100 routes | 71,415 | 57,219 | 125% | 1.3 ms | 2.4 ms |
| 100 routes, rate limiting | 64,392 | 20,374 | 316% | 1.5 ms | 11.1 ms |
| 100 routes, rate limiting, API key | 57,957 | 17,958 | 323% | 1.7 ms | 12.6 ms |

Median of 3 rounds of 20 seconds on December 23, 2026. No error on either side. Between the slowest and the fastest round, Soaig
varied by 4 to 6%, and Kong by 2 to 21%: small gaps mean nothing.

### On four CPUs

The same test, with 4 workers and 256 connections, in 3 rounds of 15 seconds:

| Scenario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 147,261 | 120,384 | 122% | 2.5 ms | 3.7 ms |
| 100 routes | 143,620 | 116,736 | 123% | 2.5 ms | 4.0 ms |
| 100 routes, rate limiting | 131,815 | 63,887 | 206% | 2.7 ms | 12.2 ms |
| 100 routes, rate limiting, API key | 126,080 | 56,062 | 225% | 3.0 ms | 15.4 ms |

No error on either side here too.

### Compared with Soaig 0.3.0

On one CPU, in 4 rounds of 20 seconds, with the two versions in turn first:

| Scenario | 0.3.0, req/s | 0.4.0, req/s | Gap |
| --- | --- | --- | --- |
| 1 route | 73,547 | 73,952 | +1% |
| 100 routes | 72,961 | 73,378 | +1% |
| 100 routes, rate limiting | 65,380 | 63,593 | -3% |
| 100 routes, rate limiting, API key | 58,974 | 57,927 | -2% |

These gaps are within the variation between two rounds: the test shows no difference. The [load of each worker](operations.md#watch-the-load),
which 0.4.0 measures all the time, has no visible cost.

With the same test, 0.3.0 was 1 to 7% slower than 0.2.0. We did not measure the cause.

### Conditions

| Item | Value |
| --- | --- |
| Machine | Mac mini, Apple M5 Pro with 15 cores, 24 GB of memory, macOS 27.2.1 |
| Docker | Docker Desktop 4.102.0, virtual machine with 15 CPUs and 8.3 GB, Linux arm64 |
| Gateways | Soaig 0.4.0 and Kong 3.9.5, from their images on Docker Hub, one after the other |
| One CPU | One CPU and one worker for the gateway, one CPU for the test API, two for the load generator, 64 connections |
| Four CPUs | Four CPUs and four workers for the gateway, four CPUs for the test API, seven for the load generator, 256 connections |
| Load | wrk 4.1.0, `GET` requests over HTTP with a tiny JSON answer |
| Soaig settings | Declarative file, access logs off, quota counted on the node |
| Kong settings | Declarative file, access logs off, `policy: local` for the quota, the rest by default |

Between the steps of the test, the processor of the Mac was idle at 95% or more.

### What these numbers do not say

- **Read the ratio, not the throughput.** Docker runs in a virtual machine on this Mac, and the load generator
  shares the computer with the gateways. A server gives other numbers.
- **The gap with rate limiting is about one plugin of Kong, in one mode.** It does not say that Soaig is three times
  faster in general: without a plugin, the gap is about a quarter.
- Kong was not tuned. An expert may get more from it.
- HTTPS, large bodies, slow APIs, amd64, long runs, gRPC, and the LLM and MCP plugins are not measured. The WAF has
  [its own test](#the-impact-of-the-waf).
- We wrote Soaig and this benchmark. Run it yourself, and
  [tell us](https://github.com/soaig-org/soaig-core/issues) if a setting is unfair to Kong.

### Run it yourself

Docker is the only requirement. The [scripts](https://github.com/soaig-org/soaig-core/tree/main/bench) write the
configuration of both gateways:

```bash
git clone --branch v0.4.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/bench.Dockerfile -t soaig-bench .
SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.4.0 bench/run.sh 20 3
```

For four CPUs, on a machine that has 15:

```bash
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 CONNECTIONS=256 \
  SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.4.0 bench/run.sh 15 3
```

## The impact of the WAF

The [WAF](plugins.md#waf) reads each request with hundreds of rules, which takes computing time. It is the most expensive
plugin that we measured: here is the same gateway without it, then with it.

<!-- diagram: performance-waf -->

### A faster engine since 0.5.0

Version 0.5.0 replaces the engine of the WAF, Coraza, by an engine in Rust. On one CPU with 64 connections, it serves 4 to 11 times
more requests:

| Request | Before, req/s | After, req/s | Times | Before, p99 | After, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET` | 3,157 | 12,081 | 3.8 | 56 ms | 11 ms |
| `POST`, 1 object | 1,399 | 8,310 | 5.9 | 100 ms | 14 ms |
| `POST`, 10 objects | 274 | 3,128 | 11.4 | 316 ms | 46 ms |

The cost stays high: without the WAF, the same gateway serves about 68,000 requests per second. Measured on December 23, 2026 with a
prototype of the new engine, on the machine described above.

The measurements below are the ones of version 0.4.0, with the previous engine.

### At full load

With 64 connections, the processor of the gateway is the limit. On one CPU:

| Request | Without, req/s | With, req/s | Divided by | Without, p99 | With, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET` | 70,724 | 3,098 | 23 | 1.34 ms | 56 ms |
| `POST`, 1 object | 69,310 | 1,408 | 49 | 1.38 ms | 99 ms |
| `POST`, 10 objects | 65,964 | 246 | 268 | 1.45 ms | 352 ms |

On four CPUs:

| Request | Without, req/s | With, req/s | Divided by | Without, p99 | With, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET` | 247,995 | 10,479 | 24 | 0.44 ms | 15 ms |
| `POST`, 1 object | 247,691 | 4,653 | 53 | 0.44 ms | 24 ms |
| `POST`, 10 objects | 241,015 | 950 | 254 | 0.48 ms | 81 ms |

### At low load

With one request at a time, on one CPU, this is what the WAF adds to each request:

| Request | Without, median | With, median | Without, p99 | With, p99 |
| --- | --- | --- | --- | --- |
| `GET` | 0.07 ms | 0.34 ms | 0.10 ms | 2.49 ms |
| `POST`, 1 object | 0.07 ms | 0.64 ms | 0.11 ms | 3.14 ms |
| `POST`, 10 objects | 0.07 ms | 3.43 ms | 0.11 ms | 9.19 ms |

### What to do with it

- What counts is how many values there are to inspect: a long JSON body costs more than a short one.
- Turn it on for the routes that need it. A route without the plugin does not go through the engine.
- Give the gateway more CPUs.

Median of 3 rounds of 15 seconds, in the night of December 22 to 23, 2026, on the same machine as above, with the plugin in the mode
`block` and its other settings by default. The gateway was built on the
Mac from the code of version 0.4.0. Four CPUs means four workers. One request failed, without the plugin, in one of the 72
rounds: we do not know why, and it did not come back when we ran this case again. Attacks and large bodies are not measured.

To run it yourself:

```bash
git clone --branch v0.4.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/gateway.Dockerfile -t soaig-gateway .
docker build -f docker/bench.Dockerfile -t soaig-bench .
bench/waf.sh 15 3
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-5 LOAD_CPUS=6-7 WORKERS=4 bench/waf.sh 15 3
```

## Endurance

With nine plugins, quotas shared in Valkey and a new configuration about every 3 seconds, Soaig served 19 million
requests in 10 minutes, without an error. This is the second run: the first one counted 7 timeouts, explained below.

| Measure | Result |
| --- | --- |
| Throughput, 2 workers | 31,881 requests per second |
| Latency | 1.0 ms at the median, 6.2 ms at p99 |
| Changes of configuration | 189 |
| Memory of the workers | 195 MB early in the test, 193 MB at the end |

- At this load, `http-log` and `fluent-bit` could not send everything: log entries were lost. The requests were not
  affected.
- The memory was stable. Ten minutes are too short to rule out a slow leak. Longer tests will follow.

### Timeouts that the load generator invents

wrk 4.1.0 reads the clock of the machine. When this clock steps back, wrk counts timeouts that did not happen. This time, we recorded
every step of the clock:

- In another test of this session, one round counted 63 timeouts. The clock stepped back by 2.7 ms during this round.
- The first endurance test counted 7 timeouts in 19.1 million requests. The clock stepped back by 2.9 ms during it. wrk does not date
  its errors, so the link is very likely, not proven.
- For the second one, we gave wrk a clock that never goes back: no timeout in 19.1 million requests.

The 250 timeouts that we published for 0.3.0 very likely have the same cause, and the 251 errors of 0.2.0 probably too. We also
wrote that the slowest answer had taken 6.1 ms: this proved nothing, because wrk leaves the timeouts out of this number.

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
