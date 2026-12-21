---
title: "API gateway performance and stability tests"
description: "Performance targets and stability tests of Soaig. The reports of each version will be published on this page."
---

# Performance and stability

!!! note "No measurement published yet"
    This page lists targets, not results. The report of each version will be published here, with the
    scenarios needed to reproduce it.

## Stability comes first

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
