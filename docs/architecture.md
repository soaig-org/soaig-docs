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
| Admin portal | Web application | Client of the Admin API, embedded in the control plane, planned for v1.0 |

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

This part comes with the Helm chart, which is not published yet. The gateways find the control plane by its DNS name and
prove their identity with the token of their ServiceAccount. New pods join the fleet on their own when the load grows.
See [where to run the control plane](deployment.md).
