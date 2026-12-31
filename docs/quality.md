---
title: "An API gateway tested like an industrial product"
description: "Load, faults caused on purpose, endurance, coverage: what each version of Soaig must pass before it is published, with the figures and the limits."
---

# Tested like an industrial product

A gateway stands in front of all your APIs: if it falls, everything falls. So each version of Soaig goes through the same trials before it
is published. Here they are, with the results of 0.12.0 and where to check them.

<div class="soaig-facts" markdown>
<div markdown="span">**145,000 requests/s** on four CPUs, [measured without an error](performance.md#throughput-and-latency)</div>
<div markdown="span">**41 faults** caused, twice each, before the publication</div>
<div markdown="span">**More than 97%** of the code of the gateway and the control plane run by the tests</div>
</div>

## Heavy loads, for each version

Before each version, a performance test compares it with the previous one, on the same machine and in the same rounds. So a slowdown shows
before the publication, and the page [Performance and stability](performance.md) gives the results, slowdowns included.

- **Throughput**: about 71,000 requests per second on one CPU and 145,000 on four, without a plugin.
- **With the WAF**: 13,000 `GET` requests inspected per second on one CPU, and 54,000 on four.
- **Under load for 20 minutes**, with 379 changes of configuration: no error, and a memory that stayed at 56 MB.

An example: this test showed that 0.11.0 lost 3.6% in HTTPS on one CPU, when each request opens a new connection. 0.12.0 fixed it, and is
now faster than the two versions before.

## Faults caused on purpose

A [chaos test](https://github.com/soaig-org/soaig-core/tree/main/tests/chaos) breaks two gateways and everything around them, in a random
order and up to three faults at a time. Meanwhile, clients check every answer.

<!-- diagram: faults -->

It knows 41 faults: a network that is cut or slow, processes killed or frozen, a full disk, servers that no longer answer, 2,000 clients
that never finish their request. After each one, everything must work as before.

**Without this test passed, nothing is published**: the images only leave after it. For 0.12.0, each fault was caused twice, in 42 steps.
The result is [public](https://github.com/soaig-org/soaig-core/actions/runs/52816747311).

## One hour of load every night

[Every night](https://github.com/soaig-org/soaig-core/actions/workflows/endurance.yml), Soaig serves one hour of traffic while its
configuration keeps changing. A single lost request, or a memory that grows, and the test fails.

On 30 December 2026, it served about 31 million requests on a machine of GitHub, without an error. The memory of the workers went from 72
to 73 MB.

## A high test coverage

The share of the lines of code that the tests run, read in the checks of 0.12.0 and of the
[marketplace](https://github.com/soaig-org/soaig-marketplace) on the same day:

| Part | Coverage | Required minimum |
| --- | --- | --- |
| Gateway and the plugins of its image, in Lua | 99.4% | 99% |
| Plugins of the marketplace, in Lua | 99.9% | 99% |
| Control plane, agent and `soaigctl`, in Go | 97.6% | 97% |
| Engine of the WAF, in Rust | 98.9% | 97% |
| Engine of `data-mapper`, in Rust | 97.7% | 97% |

Below the minimum, the change is refused. The entry points of the programs and the generated code do not count: the integration tests run
them.

## Before each publication

- **The images that are tested are the images that are published.** They are built and tested on amd64 and on arm64, then copied as they are.
- **They are signed**, and [scanned every day](security.md#from-the-code-to-your-servers) for known vulnerabilities.
- **You can do it all again**: the tests, their commands and their results are in
  [soaig-core](https://github.com/soaig-org/soaig-core).

## What these tests do not prove

**Soaig is not ready for production before version 1.0.** These trials prepare that version, they do not replace it.

- The endurance test lasts one hour. The goal of 1.0 is [24 hours](performance.md#stability-goals).
- The performance tests run on a single Mac, on arm64. Your figures will be different.
- The WAF refuses what it has no time to inspect. With 5,000 connections, that is many `POST` requests on one CPU, and none on four.
- The chaos test does not cover Kubernetes or a failure of the DNS.
- No third party has [audited](security.md#known-limits) Soaig.
