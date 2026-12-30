---
title: "API gateway architecture: OpenResty and Go"
description: "How Soaig works: gateways without a database, a Go control plane, signed configuration snapshots over gRPC and mTLS."
---

# Architecture

Soaig separates the traffic from its administration. The gateways serve requests, the control plane
manages the configuration, and only the control plane touches the database.

<!-- diagram: architecture -->

## Components

| Component | Technology | Role |
| --- | --- | --- |
| Gateway | OpenResty (NGINX and LuaJIT) | Runs the plugins and forwards the requests |
| Control plane | Go, PostgreSQL | Checks and stores the configuration, serves the Admin API |
| Admin portal | Web application | Client of the Admin API, embedded in the control plane |

Here is what runs in each container, and what you can connect around it. The control plane feeds as many gateways
as you need. The dashed boxes are [optional](integrations.md).

<!-- diagram: components -->

A gateway can also [run alone](integrations.md#what-soaig-really-needs), with a configuration file: it then needs nothing from the upper half.

### The connections to open

| From | To | Port | Protocol |
| --- | --- | --- | --- |
| Your clients | Gateway | 8000, 8443 | HTTP, HTTPS |
| Browser, `soaigctl`, scripts | Control plane | 8001 | HTTP |
| Agent of the gateway | Control plane | 8005 | gRPC over mTLS |
| Control plane | PostgreSQL | 5432 | PostgreSQL |
| Prometheus | Gateway | 8100 | HTTP |
| Control plane | Marketplace, Let's Encrypt, if you use them | 443 | HTTPS |

These are the default ports, and [settings](settings.md) change them. Only 8000 and 8443 are for the internet. Keep 8001 and 8100 private.
The agent opens the connection to the control plane, which never calls a gateway: a gateway needs no open port for its administration.

## Small on purpose

Being light is the first rule of Soaig, and it decides what enters the code:

- **A small core.** It routes, balances the load and ends HTTPS. Authentication, quotas, metrics, WAF and AI are plugins.
- **Off by default.** A plugin only runs on the requests of the services, routes or consumers where you turn it on, or of the
  workspace when you choose nothing smaller.
- **Few parts.** The gateway starts with one container and one file. PostgreSQL only comes with the control plane, and Redis only
  for what several gateways share.
- **Your own list.** `SOAIG_PLUGINS=key-auth,rate-limiting` limits a gateway to these plugins. It refuses a configuration that
  uses another one. An administrator can also [choose the plugins of each workspace](admin-api.md#choose-the-plugins-of-a-workspace).

| Measured on version 0.11.0 | |
| --- | --- |
| Image of the gateway, to download | 25 MB, instead of 44 MB in version 0.10.0 |
| Image of the control plane with the portal, to download | 11 MB |
| Memory of a gateway at rest | About 28 MB |

The images are the ones for amd64, compressed. The memory is the one of the container with one worker and one route, without
traffic: it grows with the workers, the configuration and the load.

The image only has the 14 plugins that most APIs need. An administrator installs the others, such as `waf` or `llm-proxy`, from the
[marketplace](marketplace.md), without building an image: you only carry what you use.

## The path of a request

<!-- diagram: request -->

1. The router picks the route from the host, the path, the method and the headers.
2. The access plugins identify the consumer, then apply its rights and its quotas.
3. The balancer picks a healthy target and forwards the request.
4. The response goes through the plugins and is sent to the client.
5. Metrics and logs are recorded after the response.

None of these steps queries PostgreSQL or the control plane. When quotas are shared, the gateways count
together through Redis or Valkey, and each one counts alone if it stops.

## Configuration without interruption

The control plane compiles the configuration into a signed and versioned snapshot. Each gateway opens a
gRPC connection protected by mTLS, receives the snapshot, checks its signature, then swaps it in while
the requests in progress finish with the previous one.

If the control plane stops, the gateways keep serving. The last snapshot is kept on disk, so a gateway
can even restart without it.

## On Kubernetes

With the [Helm chart](deployment.md#install-the-chart), the gateways find the control plane by its DNS name and
prove their identity with the token of their ServiceAccount. New pods join the fleet on their own when the load grows.
See [where to run the control plane](deployment.md).
