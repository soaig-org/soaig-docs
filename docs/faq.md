---
title: "FAQ: license, Kong, database, MCP"
description: "Frequently asked questions about Soaig: status, license, Kong, database, MCP, languages of the plugins."
---

# FAQ

??? question "Can I use Soaig in production?"
    Not yet. The first versions are there to try it and to tell us what is missing. The [roadmap](roadmap.md) shows what comes first.

??? question "Is everything really open source?"
    Yes. The gateway, the control plane, the admin portal and the official plugins are under the Apache
    2.0 license. There is no paid edition with reserved features.

??? question "How does Soaig relate to Kong?"
    Soaig is an independent project. It takes up the same proven base, OpenResty and Lua plugins, and
    similar notions: services, routes, consumers, plugins. The code is not Kong's, and Kong plugins do not
    run on Soaig as they are.

??? question "Do I need a database?"
    Not to serve requests: the gateways have none. PostgreSQL is only needed by the control plane, and the
    standalone mode does without both.

??? question "Do I need the AI part?"
    No. It is a set of plugins. If you do not enable them, Soaig is a plain API gateway.

??? question "What does minimalist mean for Soaig?"
    A small core, and plugins that are off until you need them. A feature that can be a plugin does not enter the core. See
    [Small on purpose](architecture.md#small-on-purpose).

??? question "Why Lua for the plugins?"
    Lua runs inside NGINX, without a call to another process on each request. Other languages are planned
    after v1.0 through an external runner, for heavier plugins.

??? question "Where can I ask a question?"
    On [Discord](https://discord.gg/WNWESv4jex). For a bug, open an
    [issue](https://github.com/soaig-org/soaig-core/issues).

??? question "What does Soaig mean?"
    "So AI Gateway": **So**, **AI**, **G**ateway.

??? question "What is the mascot of Soaig?"
    A marmoset: one of the smallest monkeys, light and quick.
