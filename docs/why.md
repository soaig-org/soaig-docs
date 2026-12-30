---
title: "Why an API and AI gateway? For CIOs and developers"
description: "The problems that Soaig solves, for the person who runs the IT and for the one who writes the APIs, and when you do not need a gateway."
---

# Why Soaig?

Your company has more and more APIs, more and more people who call them, and now AI agents and models. Each project protects them in
its own way. Soaig puts one door in front of all of them, with the same rules for everyone.

[I run the IT](#you-run-the-it){ .md-button .md-button--primary }
[I write the APIs](#you-write-the-apis){ .md-button }

## You run the IT

| Your question | Without a gateway | With Soaig |
| --- | --- | --- |
| Who can call our APIs? | Each project has its own keys and its own rules | One place for the [identities, the rights and the quotas](plugins/access.md) |
| Who stops the attacks? | Each application defends itself | A [web application firewall](waf.md) in front of all of them, with the rules of OWASP |
| Who changed this rule? | You search in the code of ten projects | An [audit log](admin-api.md#users-and-roles) tells who, when, and what was there before |
| How much AI do we consume? | You find out on the invoice | An [amount of tokens](plugins/ai.md#token-budget) for each client, per day or per month, and a refusal beyond it |
| Where are the keys of the AI providers? | In the code and on the laptops | In a [file of the gateway](ai-gateway.md#llm-gateway): the teams use a Soaig key |
| What happens if the administration stops? | It depends on the tool | The gateways [keep serving](architecture.md#configuration-without-interruption) their last configuration |

### Keep control without slowing the projects

One control plane can serve the whole company. Each project has its [workspace](portal.md#workspaces), changes only its own APIs, and
can run [its own gateways](deployment.md#separate-the-projects). People sign in with
[the account of the company](admin-api.md#single-sign-on).

### Stay independent

- Soaig is under the Apache 2.0 license, with no paid edition and no reserved feature.
- It runs on your servers or in your cloud. The traffic does not go through us.
- It speaks open standards, and the [other tools are optional](integrations.md).
- The configuration is a readable file, which you can take out at any time.

## You write the APIs

### What you no longer write

- The check of the keys and of the [tokens](plugins/access.md#jwt), and the refusals that go with it.
- The [quotas](plugins/traffic.md#rate-limiting), and the count between several servers.
- The [headers for the browsers](plugins/traffic.md#cors), the access logs, the [metrics](plugins/observability.md#prometheus) and the
  [traces](plugins/observability.md#opentelemetry).
- The retries and the [health checks](operations.md#health-checks) when a server is down.

Your code receives the requests that passed, and does what only it can do.

### How you work with it

This file publishes an API, asks for a key and sets a quota:

```yaml
format: soaig/v1

services:
  - { name: orders, host: orders.internal, port: 8080 }

routes:
  - { name: orders, service: orders, paths: [/orders] }

plugins:
  - { name: clients, plugin: key-auth, service: orders }
  - name: quota
    plugin: rate-limiting
    service: orders
    config: { limits: [{ window: minute, limit: 100 }] }
```

It lives in Git, next to your code. `soaigctl` checks it, shows what will change, then applies it in a few seconds, without cutting
the requests in progress. You prefer a screen or a script? The [portal](portal.md) and the [Admin API](admin-api.md) do the same.

- **On your computer**: [a few commands](getting-started.md) start everything with Docker.
- **For AI agents**: your API becomes a set of [MCP tools](ai-gateway.md#exposing-an-api-in-one-click), without rewriting it.
- **For a rule of your own**: write a [plugin in Lua](plugins.md#writing-a-plugin).

Still comparing? See [Soaig next to the other gateways](comparison.md).

## When you do not need it

- You have one API, called by one application that you also write. A library in your code is enough.
- You need a gateway in production today. Version 0.12 is there to try: the [roadmap](roadmap.md) says what is missing before 1.0.
- You want someone else to run it for you. Soaig is not sold as a service.

A gateway also adds one step to each request, and one more program to run. We
[measured the first](performance.md), and kept the second [small on purpose](architecture.md#small-on-purpose).

[Try Soaig](getting-started.md){ .md-button .md-button--primary }
