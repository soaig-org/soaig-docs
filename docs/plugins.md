---
title: "Plugins: JWT, rate limiting, CORS, OpenTelemetry"
description: "The official Soaig plugins and their settings, how plugins apply to a request and how to write your own in Lua."
---

# Plugins

Authentication, quotas, metrics: every policy of Soaig is a plugin. You enable the ones you need, and
the others do not run: this is how Soaig [stays light](architecture.md#small-on-purpose).

<!-- diagram: request -->

Fourteen are in the image of the gateway. An administrator [installs the others](marketplace.md#install-a-plugin) from the marketplace, on
all the gateways at once. Choose one to read what it does, where to find it, an example and all its settings.

## Access

Recognize your clients, then decide what they may use. [The settings of these plugins](plugins/access.md).

<!-- plugins: access -->

## Security

Stop the unwanted addresses and countries, the attacks, and those who insist. Close an API at given hours. [The settings of these plugins](plugins/security.md).

<!-- plugins: security -->

## Traffic

Set quotas and limits, answer the browsers, keep answers in memory and give a price to each call. [The settings of these plugins](plugins/traffic.md).

<!-- plugins: traffic -->

## Transformation

Change the headers, the parameters and the JSON, without a change in your API. [The settings of these plugins](plugins/transformation.md).

<!-- plugins: transformation -->

## AI

Open your APIs to agents, and control what your models cost. [The settings of these plugins](plugins/ai.md).

<!-- plugins: ai -->

## Observability

Measure, trace and record the requests. [The settings of these plugins](plugins/observability.md).

<!-- plugins: observability -->

Each plugin is under the Apache 2.0 license. Some use parts of other projects: see the [licenses of the plugins](plugins/licenses.md).

## Coming next

| Plugin | Planned for |
| --- | --- |
| Traffic split | v1.0 |
| [MCP proxy, your own MCP Apps](ai-gateway.md) | Planned |

## Where a plugin applies

A plugin can be bound to a whole workspace, to a service, to a route or to a consumer. A consumer can be
combined with a service or a route. The page of each plugin says where it applies.

When several levels have the same plugin, the most precise one wins: see [Order of the plugins](plugins/order.md).

## Writing a plugin

A plugin is a folder with four files. Start from
[soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template).

| File | Role |
| --- | --- |
| `handler.lua` | The code, which only uses the `soaig` module |
| `schema.json` | The JSON Schema of its settings, checked by the Admin API and the command line |
| `plugin.yaml` | Name, version, `author` and `summary` (optional, shown in the portal), phases, priority, where it can be bound, `protocols` (`http` alone by default, add `grpc` if it needs no body), supported Soaig versions |
| `logo.svg` | Its logo, optional: an SVG image of 16 KiB at most, that holds everything it draws |

The portal presents the plugin with two more fields of `plugin.yaml`, from version 0.12.0. They are optional, and an older version ignores
them.

| Field | Content |
| --- | --- |
| `description` | For whom it is and what to know before using it, in 1000 characters at most |
| `issues` | The address where people report a problem. It starts with `https://` |

To try it, [send it from the portal](marketplace.md#try-your-own-plugin). To put it on the machines instead,
put it in `/etc/soaig/plugins/<name>` and allow it on the gateway with `SOAIG_PLUGINS=bundled,installed,<name>`: `bundled` for
the plugins of the image, `installed` for the ones of the [marketplace](marketplace.md). Give the
control plane a folder with the same plugins in `SOAIG_PLUGINS_DIR`: it checks their settings.

A plugin of this folder replaces the one of the image that has the same name, from version 0.6.0. It then keeps its version when you update
the image: update it too.

!!! warning "A plugin is trusted code"
    Plugins run in the process of the gateway. Only load plugins you have reviewed or whose author you
    trust.
