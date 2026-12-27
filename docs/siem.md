---
title: "Send security events to your SOC"
description: "Give the attacks, the refused accesses, the sign-ins and the changes of Soaig to the SIEM of your security team, in the OCSF format."
---

# Security events for a SOC

A security team watches everything in one product, its SIEM. Soaig does not replace it: it sends it what happens, in
[OCSF](https://ocsf.io), a format that several products share. Two parts of Soaig send, each on its own, and both are off by default.

| Who sends | What | Turned on by |
| --- | --- | --- |
| The gateways | Attacks and refused accesses | The plugin `siem` |
| The control plane | Sign-ins, changes and [problems](monitoring.md) | `SOAIG_SIEM_URL` |

## From the gateways

```yaml
plugins:
  - name: siem
    plugin: siem
    config:
      url: https://splunk.example.com:8088/services/collector/event
      format: splunk
      secret: splunk
```

The address and the secret are the ones of the guides for [Splunk](splunk.md) and [Datadog](datadog.md). For another product, leave
`format` out: any server that accepts a JSON array works. The token then goes in the header `Authorization`, after `Bearer`.
`header_name` and `scheme` change this.

`events` chooses what is sent, and takes the first three by default:

| Value | Requests |
| --- | --- |
| `attack` | What [`waf`](plugins/security.md#waf) found suspicious, refused or not |
| `unauthorized` | Refused by the gateway with the status 401, for instance for a wrong key |
| `forbidden` | Refused by the gateway with the status 403, for instance by [`acl`](plugins/access.md#acl) |
| `banned` | Refused by [`ban`](plugins/security.md#ban) |
| `over_limit` | Refused by [`rate-limiting`](plugins/traffic.md#rate-limiting) or [`connection-limiting`](plugins/traffic.md#connection-limiting) |
| `under_attack` | Refused by [`under-attack`](plugins/security.md#under-attack) |

The last three can be a great many during a flood. A 401 or a 403 of your API is not sent, and neither is a request that matches no
route.

## From the control plane

| Variable | Value |
| --- | --- |
| `SOAIG_SIEM_URL` | Address that receives the events. It turns the [monitoring](monitoring.md) on too |
| `SOAIG_SIEM_FORMAT` | `json`, the default, `splunk` or `datadog` |
| `SOAIG_SIEM_TOKEN` | Token of the receiver |
| `SOAIG_SIEM_HEADER_NAME`, `SOAIG_SIEM_SCHEME` | Header of the token and word before it, when the ones of the format do not fit |

It sends who signs in and who fails to, who changes what, and the problems when they begin and when they end. What happened before
the first start with this address is not sent.

## What your team receives

| Class of OCSF 1.4.0 | Events |
| --- | --- |
| HTTP Activity, 4002 | Attacks and refused accesses |
| Authentication, 3002 | Sign-ins to the portal |
| Entity Management, 3004 | Changes of the configuration, the users and their rights |
| Detection Finding, 2004 | Problems |

`metadata.event_code` says what the event is, in one word. In Splunk, the sourcetype is `ocsf:soaig`. In Datadog, the fields are under
`ocsf`.

**What never leaves**: the bodies, the headers, the parameters and the keys of the requests, and the content of a change. The name that
somebody typed to sign in is only sent when a user has it.

## With a lot of traffic

Each worker sends one batch at a time, and waits for the answer. What it can send in a second is the size of a batch divided by the
time of an answer: with batches of 200 events, the default, and a product that answers in 100 ms, 2,000 events. What comes faster
waits, then is lost: the requests never wait for it.

A distant product, such as a cloud, answers slowly. If `soaig_queue_dropped_total` grows, send larger batches, in `siem` and in
[`http-log`](plugins/observability.md#http-log):

```yaml
batch_size: 1000
```

The product must accept a body of 1 or 2 MB. Datadog takes 1,000 entries at most.

## When the SIEM is down

- **The gateways** keep up to 10,000 events for each worker, in memory, for five minutes. They count what they lose in
  `soaig_queue_dropped_total{plugin="siem"}`: put an alert on it.
- **The control plane** keeps its events in the database for seven days, and sends them when the SIEM is back. The failed sign-ins
  are in memory, 1,000 at most. An event may arrive twice, with the same `metadata.uid`.

A SIEM that refuses an event of the control plane blocks the next ones: its logs say so.

!!! note "What was tried"
    The events were checked against the OCSF 1.4.0 schema, and found again in Splunk Enterprise 10.9.0. They were not tried yet
    with Splunk Enterprise Security, Elastic or a Datadog account.
