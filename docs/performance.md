---
title: "API gateway performance: throughput and latency"
description: "How many requests Soaig 0.5.0 serves on one and four CPUs, with and without HTTPS, its latency, the cost of its WAF, and the commands to run the test again."
---

# Performance and stability

On one CPU, Soaig 0.5.0 serves about 73,000 requests per second without a plugin, and 59,000 with a quota and an API key. The
conditions and the limits of this test are below: read them with the numbers.
[HTTPS](#with-https) and the [WAF](#the-impact-of-the-waf) are measured apart.

The calculator of [Size your infrastructure](sizing.md) turns these numbers into gateways, CPUs and memory for your traffic.

## Throughput and latency

<!-- diagram: performance -->

| Scenario | 1 CPU, req/s | 1 CPU, p99 | 4 CPUs, req/s | 4 CPUs, p99 |
| --- | --- | --- | --- | --- |
| 1 route | 74,111 | 1.3 ms | 145,802 | 2.6 ms |
| 100 routes | 72,738 | 1.3 ms | 142,104 | 2.5 ms |
| 100 routes, rate limiting | 64,405 | 1.5 ms | 131,598 | 2.9 ms |
| 100 routes, rate limiting, API key | 58,733 | 1.7 ms | 125,205 | 3.1 ms |

Median of 3 rounds of 15 seconds, in the night of December 23 to 24, 2026. No error. On one CPU, the slowest and the fastest round
differ by 2 to 6%: small gaps mean nothing.

### Compared with Soaig 0.4.0

In the same rounds, with the two versions in turn first:

| Scenario | 0.4.0, 1 CPU | 0.5.0, 1 CPU | 0.4.0, 4 CPUs | 0.5.0, 4 CPUs |
| --- | --- | --- | --- | --- |
| 1 route | 75,529 | 74,111 (-2%) | 146,913 | 145,802 (-1%) |
| 100 routes | 71,823 | 72,738 (+1%) | 142,401 | 142,104 (0%) |
| 100 routes, rate limiting | 63,613 | 64,405 (+1%) | 132,149 | 131,598 (0%) |
| 100 routes, rate limiting, API key | 56,481 | 58,733 (+4%) | 127,085 | 125,205 (-1%) |

These gaps are within the variation between two rounds: the test shows no difference. Under this load, a gateway in 0.5.0 takes a few
megabytes more: 37 to 43 MB instead of 33 to 38 MB with one CPU, 80 to 87 MB instead of 75 to 81 MB with four.

### Version 0.11.0 next to 0.10.0

The two versions in the same rounds, on the same machine. Requests per second:

| Case | 0.10.0, 1 CPU | 0.11.0, 1 CPU | 0.10.0, 4 CPUs | 0.11.0, 4 CPUs |
| --- | --- | --- | --- | --- |
| Tiny answer, over HTTP | 61,759 | 62,565 (+1%) | 137,683 | 136,510 (-1%) |
| Access log on | 53,916 | 53,949 (0%) | 117,529 | 119,390 (+2%) |
| HTTPS, connections kept | 58,364 | 57,415 (-2%) | 125,667 | 125,483 (0%) |
| HTTPS, a new connection each time | 5,170 | 4,987 (-4%) | 16,982 | 17,070 (+1%) |
| Quota | 53,125 | 52,902 (0%) | 125,190 | 124,763 (0%) |
| Quota and API key | 50,478 | 49,483 (-2%) | 120,030 | 119,521 (0%) |
| `jwt`, the same token each time | 42,760 | 42,633 (0%) | 113,894 | 112,091 (-2%) |
| `pricing` with a budget | 55,936 | 55,075 (-2%) | 128,078 | 127,166 (-1%) |
| `waf`, `GET` | 13,390 | 13,340 (0%) | 50,092 | 49,625 (-1%) |
| `waf`, `POST` with 10 objects | 3,296 | 3,287 (0%) | 12,038 | 11,985 (0%) |
| Answers of 1 MB | 2,292 | 2,289 (0%) | 10,822 | 10,841 (0%) |

**HTTPS loses 3.6% on one CPU when each request opens a new connection**, even without mutual TLS. Measured again in 7 rounds, 0.11.0 was behind
in each of them. The loss does not appear on four CPUs, nor when the clients keep their connections.

The other gaps are within the variation between two rounds. Without a plugin, measured again in 7 rounds, 0.11.0 is 1% lower on one CPU: a small
loss is possible. The lighter image changes nothing to the throughput.

Under load for 10 minutes, with 189 changes of the configuration, the gateway made no error and its memory went from 65 to 67 MB.

#### The cost of mutual TLS

100 routes without a plugin, in 0.11.0, with the [certificate of the client](operations.md#mutual-tls) checked or not. Requests per second:

| Connections | CPUs | HTTPS | Mutual TLS |
| --- | --- | --- | --- |
| Kept | 1 | 58,735 | 57,202 (-3%) |
| Kept | 4 | 126,481 | 125,029 (-1%) |
| A new one for each request | 1 | 5,135 | 3,288 (-36%) |
| A new one for each request | 4 | 17,172 | 11,594 (-32%) |

The gateway checks the certificate when the connection opens. So the cost is small for clients that keep their connections, and takes about a
third of the throughput for clients that open one for each request. The certificates are ECDSA P-256, signed directly by the authority: RSA keys
or a longer chain would give other figures.

Median of 3 rounds of 10 seconds, 5 for the WAF and mutual TLS, on December 29, 2026, with images built on the Mac for arm64. No error in these
tables. The access log is off, except on its line. The new plugins, mutual TLS towards a service and amd64 are not measured.

### Version 0.10.0 next to 0.9.0

The two versions in the same rounds, on the same machine. Requests per second:

| Case | 0.9.0, 1 CPU | 0.10.0, 1 CPU | 0.9.0, 4 CPUs | 0.10.0, 4 CPUs |
| --- | --- | --- | --- | --- |
| Tiny answer, over HTTP | 58,313 | 59,081 (+1%) | 135,121 | 135,036 (0%) |
| Access log on | 53,094 | 53,547 (+1%) | 115,934 | 117,044 (+1%) |
| HTTPS, connections kept | 56,911 | 55,218 (-3%) | 124,265 | 123,982 (0%) |
| Quota | 53,924 | 55,582 (+3%) | 122,956 | 122,583 (0%) |
| Quota and API key | 48,496 | 49,017 (+1%) | 117,840 | 117,800 (0%) |
| `jwt`, the same token each time | 43,375 | 41,919 (-3%) | 110,432 | 110,800 (0%) |
| `pricing` with a budget | 56,107 | 56,559 (+1%) | 125,987 | 127,119 (+1%) |
| `waf`, `GET` | 13,249 | 13,285 (0%) | 49,054 | 49,224 (0%) |
| `waf`, `POST` with 10 objects | 3,120 | 3,274 (+5%) | 11,396 | 11,904 (+4%) |
| Answers of 1 MB | 2,386 | 2,285 (-4%) | 10,617 | 10,590 (0%) |

**The loss of the WAF in 0.9.0 is gone.** Its engine is the same, compiled with Rust 1.98 instead of 1.99. Version 0.10.0 was ahead in each of the
5 rounds, on one CPU and on four.

The other gaps are within the variation between two rounds. The three largest losses on one CPU shrink when they are measured again in 7
rounds: 1% for HTTPS, 2% for `jwt` and 2% for the answers of 1 MB. The tiny answer over HTTP is then 2% lower on one CPU: a small loss is
possible there. On four CPUs, the test shows none.

Under load for 10 minutes, with 188 changes of the configuration, the gateway made no error and its memory did not grow.

Median of 3 rounds of 10 seconds, 5 for the WAF, on December 28, 2026, with images built on the Mac for arm64. No error in this table. The access
log is off, except on its line. `redirect`, the Gateway API and amd64 are not measured.

### Version 0.9.0 next to 0.8.0

The two versions in the same rounds, on the same machine. Requests per second:

| Case | 0.8.0, 1 CPU | 0.9.0, 1 CPU | 0.8.0, 4 CPUs | 0.9.0, 4 CPUs |
| --- | --- | --- | --- | --- |
| Tiny answer, over HTTP | 60,725 | 59,316 (-2%) | 136,750 | 135,745 (-1%) |
| Access log on | 53,089 | 53,529 (+1%) | 119,104 | 117,556 (-1%) |
| HTTPS, connections kept | 57,656 | 55,518 (-4%) | 127,083 | 125,332 (-1%) |
| Quota | 52,883 | 53,771 (+2%) | 123,766 | 124,272 (0%) |
| Quota and API key | 50,607 | 51,019 (+1%) | 119,652 | 118,743 (-1%) |
| `jwt`, the same token each time | 43,156 | 42,650 (-1%) | 111,854 | 112,031 (0%) |
| `pricing` with a budget | 54,632 | 54,260 (-1%) | 127,663 | 127,707 (0%) |
| `waf`, `GET` | 13,838 | 13,521 (-2%) | 50,218 | 49,809 (-1%) |
| `waf`, `POST` with 10 objects | 3,221 | 3,072 (-5%) | 12,007 | 11,480 (-4%) |
| Answers of 1 MB | 2,340 | 2,312 (-1%) | 10,716 | 10,530 (-2%) |

**The WAF inspects about 4% fewer JSON requests.** The rules and the engine are the same: the cause is the new version of the compiler, Rust
1.99. The same code compiled with Rust 1.97 gives the throughput of 0.8.0 again. The rest stays within the usual variation between two
rounds: measured again in 7 rounds, HTTPS on one CPU is 1% lower.

Median of 3 rounds of 10 seconds, on December 27, 2026, with images built on the Mac for arm64. No error. The access log is off, except on its
line. The new plugins and amd64 are not measured.

### Version 0.8.0 is as fast as 0.7.0

The two versions in the same rounds, on the same machine. Requests per second:

| Case | 0.7.0, 1 CPU | 0.8.0, 1 CPU | 0.7.0, 4 CPUs | 0.8.0, 4 CPUs |
| --- | --- | --- | --- | --- |
| Tiny answer, over HTTP | 60,078 | 61,547 (+2%) | 135,625 | 136,573 (+1%) |
| Access log on | 53,540 | 52,585 (-2%) | 118,565 | 118,406 (0%) |
| HTTPS, connections kept | 57,453 | 57,013 (-1%) | 126,565 | 126,212 (0%) |
| Quota | 55,087 | 52,317 (-5%) | 125,121 | 124,688 (0%) |
| Quota and API key | 50,107 | 50,900 (+2%) | 120,138 | 119,156 (-1%) |
| `jwt`, the same token each time | 41,484 | 41,969 (+1%) | 111,291 | 111,285 (0%) |
| `waf`, `GET` | 13,721 | 13,741 (0%) | 50,163 | 50,049 (0%) |
| Answers of 1 MB | 2,374 | 2,408 (+1%) | 10,407 | 10,746 (+3%) |

The quota alone is 5% lower on one CPU. Measured again in 7 rounds on the final code, the gap falls to 1%: it was variation between two rounds.
The memory is the same within a few megabytes. The new conditions of the WAF rules cost nothing to those who do not use them.

Median of 3 rounds of 10 seconds, on December 26, 2026, with images built on the Mac shortly before the final version. No error. The access log is
off, except on its line. The Kubernetes Ingress is not measured.

### Version 0.7.0 is as fast as 0.6.0

The two versions in the same rounds, on the same machine. Requests per second:

| Case | 0.6.0, 1 CPU | 0.7.0, 1 CPU | 0.6.0, 4 CPUs | 0.7.0, 4 CPUs |
| --- | --- | --- | --- | --- |
| Tiny answer, over HTTP | 60,162 | 60,714 (+1%) | 136,953 | 137,302 (0%) |
| Access log on | 54,046 | 53,783 (0%) | 118,910 | 119,325 (0%) |
| HTTPS, connections kept | 57,862 | 57,515 (-1%) | 125,950 | 126,732 (+1%) |
| Answers of 1 MB | 2,520 | 2,442 (-3%) | 9,669 | 9,734 (+1%) |
| `jwt`, the same token each time | 44,752 | 42,228 (-6%) | 112,698 | 112,334 (0%) |
| `pricing`, without a budget | 59,866 | 58,149 (-3%) | 135,509 | 133,097 (-2%) |

The gaps of 3 and 6% on one CPU, for the answers of 1 MB and `jwt`, are not there on four CPUs: we read them as variation between two
rounds. `pricing` is 2 to 3% lower on both. Case by case, the memory is the same within 3 MB.

What is new has a price: with a [budget](plugins/traffic.md#cost-budget) that refuses the calls, `pricing` serves 5 to 6% fewer requests
than without a budget: 54,419 per second on one CPU and 126,364 on four. The gateway read a file: the exchange with the control plane is not measured.

Median of 3 rounds of 10 seconds, on December 25, 2026, with images built on the Mac. No error. The access log is off, except on its line.

### What version 0.6.0 changes

Version 0.6.0 is measured against 0.5.0 in the same rounds, on the same machine. The other tables of this page are the ones of 0.5.0.
Requests per second:

| Case | 0.5.0, 1 CPU | 0.6.0, 1 CPU | 0.5.0, 4 CPUs | 0.6.0, 4 CPUs |
| --- | --- | --- | --- | --- |
| Access log on | 41,078 | 53,550 (+30%) | 96,036 | 118,916 (+24%) |
| Answers of 64 KB | 13,464 | 30,530 (×2.3) | 44,908 | 82,215 (×1.8) |
| Answers of 1 MB | 880 | 2,337 (×2.7) | 3,587 | 10,224 (×2.9) |
| `jwt`, the same token each time | 27,184 | 41,587 (+53%) | 83,565 | 110,656 (+32%) |
| `jwt`, a different token each time | 26,718 | 24,265 (-9%) | 81,364 | 77,351 (-5%) |
| Answers of 1 KB, over HTTP | 64,914 | 60,120 (-7%) | 144,028 | 140,348 (-3%) |

The gateway now reads the answers in larger pieces. This makes the large ones much faster, and costs a little on the small ones. Over HTTPS,
the throughput is 0 to 3% lower.

Median of 3 rounds of 10 seconds, on December 24, 2026, with images built on the Mac. No error. The access log is off, except on its line.

## With HTTPS

The same test with 100 routes and no plugin. The encryption costs little. Opening a connection costs a lot:

| Clients | 1 CPU, req/s | 1 CPU, p99 | 4 CPUs, req/s | 4 CPUs, p99 |
| --- | --- | --- | --- | --- |
| Connections kept, HTTP | 66,610 | 1.4 ms | 149,568 | 2.5 ms |
| Connections kept, HTTPS | 59,452 | 1.5 ms | 133,755 | 2.7 ms |
| A new connection per request, HTTP | 40,483 | 2.2 ms | 119,304 | 6.9 ms |
| A new connection per request, HTTPS | 5,269 | 12 ms | 17,176 | 27 ms |

- **On connections that stay open**, HTTPS takes 6 to 11% of the throughput, with or without a quota and an API key.
- **With a new connection for each request**, the handshake divides the throughput by 6 to 8. Let your clients keep their connections.
- The p99 starts when the request is sent. On a new connection, the client also waits for the handshake, which is not in this number.
- With HTTPS on connections that stay open, 0.5.0 serves 97% of the throughput of 0.4.0 on one CPU, and 99% on four.

Median of 3 rounds of 12 seconds, in TLS 1.3 with an ECDSA P-256 certificate. No error. The load generator had more CPUs than in the test
above, so do not compare the two tables. An RSA certificate of 2048 bits costs more: on 0.4.0, the gateway opened about three times
fewer connections with it.

## Conditions and limits

### Conditions

| Item | Value |
| --- | --- |
| Machine | Mac mini, Apple M5 Pro with 15 cores, 24 GB of memory, macOS 27.2.1 |
| Docker | Docker Desktop 4.102.0, virtual machine with 15 CPUs and 8.3 GB, Linux arm64 |
| Gateway | Soaig 0.5.0, built on the Mac from its source code. The image of 0.4.0 comes from Docker Hub |
| One CPU | One CPU and one worker for the gateway, one CPU for the test API, two for the load generator, 64 connections |
| Four CPUs | Four CPUs and four workers for the gateway, four CPUs for the test API, seven for the load generator, 256 connections |
| Load | wrk 4.1.0, `GET` requests over HTTP with a tiny JSON answer |
| Soaig settings | Declarative file, access logs off, quota counted on the node |

Between the steps of the test, the processor of the Mac was idle at 95% or more.

### What these numbers do not say

- **Do not take these numbers as the ones of your server.** Docker runs in a virtual machine on this Mac, and the load generator
  shares the computer with the gateway.
- The answers are tiny and come at once. Your APIs are slower, and they will most often be the limit.
- Large bodies, HTTP/2, slow APIs, amd64, long runs, gRPC, and the LLM and MCP plugins are not measured.
- We wrote Soaig and this benchmark. Run it yourself, and
  [tell us](https://github.com/soaig-org/soaig-core/issues) what you find.

### Run it yourself

Docker is the only requirement. The [scripts](https://github.com/soaig-org/soaig-core/tree/main/bench) write the
configuration. `run.sh` also measures another gateway, as a reference:

```bash
git clone --branch v0.5.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/bench.Dockerfile -t soaig-bench .
SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.5.0 bench/run.sh 15 3
```

For four CPUs, on a machine that has 15, then for HTTPS:

```bash
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 CONNECTIONS=256 \
  SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.5.0 bench/run.sh 15 3
UPSTREAM_CPUS=1,2 LOAD_CPUS=3-8 SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.5.0 bench/tls.sh 12 3
```

## The impact of the WAF

The [WAF](plugins/security.md#waf) reads each request with hundreds of rules, which takes computing time. It is the most expensive
plugin that we measured: here is the same gateway without it, then with it.

<!-- diagram: performance-waf -->

### At full load

With 64 connections, the processor of the gateway is the limit. On one CPU:

| Request | Without, req/s | With, req/s | Divided by | Without, p99 | With, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET` | 64,580 | 13,669 | 4.7 | 1.46 ms | 6.7 ms |
| `POST`, 1 object | 63,816 | 9,153 | 7.0 | 1.52 ms | 10 ms |
| `POST`, 10 objects | 57,541 | 3,291 | 17.5 | 1.66 ms | 25 ms |

On four CPUs, with 64 connections too:

| Request | With, req/s | With, p99 |
| --- | --- | --- |
| `GET` | 51,398 | 4.2 ms |
| `POST`, 1 object | 33,705 | 4.8 ms |
| `POST`, 10 objects | 11,843 | 6.9 ms |

We give no ratio on four CPUs: without the WAF, the result depends too much on the load generator. The same `GET` went from
128,161 to 247,454 requests per second between two of our tests.

### At low load

With one request at a time, on one CPU, this is what the WAF adds to each request. The p99 above is mostly the time that the
requests wait for a busy processor:

| Request | Without, median | With, median | Without, p99 | With, p99 |
| --- | --- | --- | --- | --- |
| `GET` | 0.08 ms | 0.13 ms | 0.10 ms | 0.19 ms |
| `POST`, 1 object | 0.07 ms | 0.17 ms | 0.11 ms | 0.25 ms |
| `POST`, 10 objects | 0.07 ms | 0.37 ms | 0.11 ms | 0.52 ms |

### A faster engine since 0.5.0

Version 0.5.0 replaces the engine of the WAF, Coraza, by an engine in Rust. On one CPU with 64 connections, it serves 4 to 11 times
more requests, on the same machine a few hours apart:

<!-- diagram: waf-engine -->

| Request | Before, req/s | After, req/s | Times | Before, p99 | After, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET` | 3,157 | 11,759 | 3.7 | 56 ms | 10 ms |
| `POST`, 1 object | 1,399 | 8,072 | 5.8 | 100 ms | 14 ms |
| `POST`, 10 objects | 274 | 3,057 | 11.2 | 316 ms | 47 ms |

Version 0.6.0 goes a little further. In the same rounds as 0.5.0, it serves 7 to 16% more requests on one CPU, and 3 to 8% on four.
On one CPU, the p99 of a `POST` with 10 objects goes from 48 to 26 ms. The memory of its engine no longer grows with the number of connections.

### What to do with it

- What counts is how many values there are to inspect: a long JSON body costs more than a short one.
- Turn it on for the routes that need it. A route without the plugin does not go through the engine.
- Give the gateway more CPUs.

Median of 3 rounds of 10 seconds, on December 24, 2026, on the same machine as above, with the plugin in the mode
`block` and its other settings by default. Four CPUs means four workers. No request failed. The full load is measured with the engine of 0.6.0, on
a gateway built just before this version, and the low load with 0.5.0: at one connection, both take the same time. Ten minutes with the WAF at full load gave no error.
Attacks and large bodies are not measured.

To run it yourself. This script gives one thread to the load generator, where we used two and seven at full load, so your results
will differ:

```bash
git clone --branch v0.6.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/gateway.Dockerfile -t soaig-gateway .
docker build -f docker/bench.Dockerfile -t soaig-bench .
UPSTREAM_CPUS=1,2 LOAD_CPUS=3,4 bench/waf.sh 10 3
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 WORKERS=4 bench/waf.sh 10 3
```

## The cost of two other plugins

Median of 3 rounds of 10 seconds, on the same machine:

- **[`geoip`](plugins/security.md#geoip)** takes 7% of the throughput with one CPU and 5% with four, when it refuses a country and
  adds the one of the client in a header.
- **[`data-mapper`](plugins/transformation.md#data-mapper)** depends on the filter and on the size of the document. Here, one filter
  rewrites each object of the request, and another one the answer, on one CPU:

| Request | Without, req/s | With, req/s | Divided by | Without, p99 | With, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET`, answer transformed | 69,739 | 20,496 | 3.4 | 1.3 ms | 5.3 ms |
| `POST`, 1 object | 68,030 | 15,466 | 4.4 | 1.4 ms | 6.2 ms |
| `POST`, 10 objects | 64,094 | 9,271 | 6.9 | 1.4 ms | 9.2 ms |

## Endurance

With nine plugins, quotas shared in Valkey and a new configuration about every 3 seconds, Soaig served 20 million
requests in 10 minutes, without an error.

| Measure | Result |
| --- | --- |
| Throughput, 2 workers | 33,492 requests per second |
| Latency | 0.9 ms at the median, 2.9 ms at p99 |
| Changes of configuration | 189 |
| Private memory of the workers | 62 MB early in the test, 63 MB at the end |

The same test with 0.7.0, then with 0.8.0, gave 32,618 and 33,600 requests per second and no error, with 63 MB from the start to the end.
With 0.9.0, it gave 32,727 requests per second and no error, with 64 MB early in the test and 65 MB at the end.

The memory was stable. Ten minutes are too short to rule out a slow leak. Longer tests will follow.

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
