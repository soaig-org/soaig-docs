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

## Small on purpose

Being light is the first rule of Soaig, and it decides what enters the code:

- **A small core.** It routes, balances the load and ends HTTPS. Authentication, quotas, metrics, WAF and AI are plugins.
- **Off by default.** A plugin only runs on the requests of the services, routes or consumers where you turn it on, or of the
  workspace when you choose nothing smaller.
- **Few parts.** The gateway starts with one container and one file. PostgreSQL only comes with the control plane, and Redis only
  for what several gateways share.
- **Your own list.** `SOAIG_PLUGINS=key-auth,rate-limiting` limits a gateway to these plugins. It refuses a configuration that
  uses another one. An administrator can also [choose the plugins of each workspace](admin-api.md#choose-the-plugins-of-a-workspace).

| Measured on version 0.7.0 | |
| --- | --- |
| Image of the gateway, to download | 44 MB, about half of version 0.4.0 |
| Image of the control plane with the portal, to download | 11 MB |
| Memory of a gateway at rest | About 27 MB |

The images are the ones for amd64, compressed. The memory is the one of the container with one worker and one route, without
traffic: it grows with the workers, the configuration and the load.

Today, the official plugins are all in the image. From version 0.6.0, an administrator can install a plugin, or another version of one,
from the [marketplace](marketplace.md), without building an image.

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
