---
description: "Soaig documentation: where to start, the vocabulary of the gateway and the list of the pages."
---

# Documentation

The documentation grows with the code. The reference of the Admin API and of the plugins will be
published here with the first version.

## Where to start

- See what Soaig needs to run: [Getting started](getting-started.md)
- Understand how it works: [Architecture](architecture.md)
- Open an API to AI agents: [AI gateway and MCP](ai-gateway.md)
- Write a plugin: [Plugins](plugins.md)
- Take part: [Contributing](contributing.md)

## Vocabulary

| Term | Meaning |
| --- | --- |
| Gateway, or data plane | Receives the requests of your clients and forwards them to your APIs |
| Control plane | Stores the configuration, serves the Admin API and the portal, feeds the gateways |
| Service | One of your APIs, with its address |
| Route | The rule that sends a request to a service: host, path, method |
| Consumer | A client of your APIs: an application, a partner, an agent |
| Plugin | A policy applied to requests, attached to a service, a route or a consumer |
| Snapshot | A complete and versioned configuration, sent to the gateways |
