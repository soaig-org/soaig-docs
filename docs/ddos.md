---
title: "DDoS: what to protect, and where"
description: "Protect your APIs from DDoS attacks: what your host must stop before the gateway, and what Soaig limits, bans and refuses by itself."
---

# Protect your APIs from DDoS attacks

A DDoS attack uses many machines to make your APIs unavailable. There are two kinds, and they are not stopped at the same place.

| The attack | What it uses up | Who stops it |
| --- | --- | --- |
| Too much data | Your Internet connection | Your host, or a service in front of your gateways |
| Too many requests | Your gateways and your APIs | Soaig, with the plugins below |

## Before the gateway

When the connection is full, your clients cannot reach the gateway any more, whatever it does. This must be stopped earlier, by
someone with a much larger network. Look first at what your host already includes, such as
[OVHcloud](https://www.ovhcloud.com/en/security/anti-ddos/) or [AWS](https://aws.amazon.com/shield/features/). You can also put a
service such as [Cloudflare](https://developers.cloudflare.com/ddos-protection/) in front.

With a service in front, two settings matter:

1. **Close the other way in.** In the firewall of your host, only accept its addresses on the ports of the gateway.
   Cloudflare [publishes its own](https://developers.cloudflare.com/fundamentals/concepts/cloudflare-ip-addresses/). Otherwise, whoever finds the address of your gateway goes
   around the protection.
2. **Tell the gateway about it.** Put the same addresses in
   [`SOAIG_TRUSTED_PROXIES`](operations.md#behind-a-load-balancer). Otherwise every client has the address of this service, and
   the limits below refuse everybody at once.

## In the gateway

These three plugins work together, on a whole workspace:

```yaml
plugins:
  - name: connections
    plugin: connection-limiting
    config:
      connections: 100
  - name: speed
    plugin: rate-limiting
    config:
      by: ip
      limits: [{ window: minute, limit: 600 }]
  - name: ban
    plugin: ban
    config:
      refusals: 1000
      period: 600
      duration: 3600
```

- [`connection-limiting`](plugins/traffic.md#connection-limiting) stops an address that keeps many requests open at once.
- [`rate-limiting`](plugins/traffic.md#rate-limiting) stops an address that sends too many of them.
- [`ban`](plugins/security.md#ban) closes the door for an hour to an address that goes on after 1000 refusals in 10 minutes.

These numbers are a start, not a rule. Many people may share one address, such as those of a company or of a mobile network: look
at your usual traffic, and leave room above it.

Others help too:

- [`geoip`](plugins/security.md#geoip) refuses the countries where you have no client.
- [`response-cache`](plugins/traffic.md#response-cache) answers in place of your API.
- [`waf`](plugins/security.md#waf) finds attacks in the requests. It costs much more than a limit: it is no answer to a flood.

Some protections are always on: the gateway closes a connection that takes more than 10 seconds to send its headers, and refuses a
body over the [limit of the service](operations.md#largest-request-body).

## During an attack

An attack that comes from thousands of addresses, each one below its limits, passes the limits above. Turn on the mode
[**under attack**](plugins/security.md#under-attack), from the page **Security** of the [portal](portal.md). The clients with a key
pass as usual. The others have much lower limits, one for each address and one for all of them together, or are all refused if
you choose so. The mode stops by itself after an hour, unless you choose another duration.

## What to expect

- During an attack, honest clients without a key may be refused too: nothing tells them from the others.
- Refusing a request still costs a little. With enough of them, the gateways are busy with refusals: the page **Fleet** of the
  [portal](portal.md) shows how full they are.
