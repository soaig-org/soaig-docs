---
description: "How Soaig works: gateways without a database, a Go control plane, signed configuration snapshots over gRPC and mTLS."
---

# Architecture

Soaig separates the traffic from its administration. The gateways serve requests, the control plane
manages the configuration, and only the control plane touches the database.

```text
Admin portal ──► Control plane ──► Gateways ──► Your APIs
(optional)       Admin API, Go     NGINX, Lua   and MCP servers
                 PostgreSQL        no database
```

## Components

| Component | Technology | Role |
| --- | --- | --- |
| Gateway | OpenResty (NGINX and LuaJIT) | Runs the plugins and forwards the requests |
| Control plane | Go, PostgreSQL | Checks and stores the configuration, serves the Admin API |
| Admin portal | Web application | Client of the Admin API, embedded in the control plane, planned for v1.0 |

## The path of a request

1. The router picks the route from the host, the path, the method and the headers.
2. The access plugins identify the consumer, then apply its rights and its quotas.
3. The balancer picks a target and forwards the request.
4. The response goes through the plugins and is sent to the client.
5. Metrics and logs are recorded after the response.

None of these steps queries a database or the control plane.

## Configuration without interruption

The control plane compiles the configuration into a signed and versioned snapshot. Each gateway opens a
gRPC connection protected by mTLS, receives the snapshot, checks its signature, then swaps it in while
the requests in progress finish with the previous one.

If the control plane stops, the gateways keep serving. The last snapshot is kept on disk, so a gateway
can even restart without it.

## On Kubernetes

This part is planned, not built yet. The gateways will find the control plane by its DNS name and will prove their identity with the token of their
ServiceAccount. New pods will join the fleet on their own when the load grows.
