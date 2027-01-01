---
title: "API gateway documentation"
description: "Soaig documentation: where to start, the vocabulary of the gateway and the list of the pages."
---

# Documentation

The documentation grows with the code: it describes what works in the latest version, and says so when a
feature is only planned.

## Where to start

- Start Soaig in a few minutes: [Quick start](getting-started.md)
- Use the web interface: [Admin portal](portal.md)
- Describe your APIs in a file, and use the command line: [Services and routes](configuration.md)
- Change the configuration from a script: [Admin API](admin-api.md)
- See the parts of Soaig on a diagram, and how they work: [Architecture](architecture.md)
- Open an API to AI agents: [AI gateway and MCP](ai-gateway.md)
- Use it in a chat: [Connect ChatGPT, Claude and Gemini](connect-ai-apps.md)
- Choose where to run the control plane: [Deployment](deployment.md)
- Serve the `Ingress` objects of a cluster: [Kubernetes Ingress](kubernetes-ingress.md)
- Set up health checks, HTTPS and shared quotas: [Operating Soaig](operations.md)
- Encrypt the traffic to your APIs, without managing certificates: [Internal certificates](internal-certificates.md)
- Find a variable of the containers: [Settings](settings.md)
- Resist a flood of requests: [DDoS attacks](ddos.md)
- Learn what is wrong, by an alert or from your AI agent: [Monitoring](monitoring.md)
- Estimate the servers for your traffic: [Size your infrastructure](sizing.md)
- Set up or write a plugin: [Plugins](plugins.md)
- Decide whether Soaig fits your security policy: [For the CISO](ciso.md)
- See what each version must pass: [Industrial quality](quality.md)
- Take part: [Contributing](contributing.md)

## Vocabulary

| Term | Meaning |
| --- | --- |
| Gateway, or data plane | Receives the requests of your clients and forwards them to your APIs |
| Control plane | Stores the configuration, serves the Admin API and the portal, feeds the gateways |
| Service | One of your APIs, with its address |
| Route | The rule that sends a request to a service: host, path, method |
| Consumer | A client of your APIs: an application, a partner, an agent |
| Plugin | A policy applied to requests, attached to a workspace, a service, a route or a consumer |
| Snapshot | A complete and versioned configuration, sent to the gateways |
