---
title: "FAQ: AI gateway, MCP, WAF, license"
description: "What is Soaig, what is an AI gateway, which LLM providers, MCP, WAF, Kubernetes, license and production: the frequent questions."
---

# FAQ

??? question "What is Soaig?"
    An open source gateway that you host yourself. It stands in front of your APIs, and gives them authentication, quotas, metrics and a
    firewall. The same gateway opens your APIs to AI agents over MCP, and calls your LLM providers. See the [features](features.md).

??? question "What is an AI gateway?"
    A gateway between your applications, your agents and the AI models. It keeps the keys of the providers, counts the tokens and
    refuses beyond a budget. It also decides which APIs an agent can call. In Soaig, it is [a family of plugins](ai-gateway.md) of the
    API gateway, with the same keys and quotas.

??? question "Which LLM providers does Soaig support?"
    It knows OpenAI, Anthropic, Mistral, Gemini and Ollama. You can also [name another server](ai-gateway.md#what-soaig-creates-for-you).
    Your applications keep the SDK of the provider: only the address and the key change.

??? question "How do I turn a REST API into an MCP server?"
    Give its OpenAPI 3 document to Soaig, in the portal or with `soaigctl`. Each operation that you choose becomes an MCP tool, without
    a change in your API. See [Exposing an API in one click](ai-gateway.md#exposing-an-api-in-one-click).

??? question "Does Soaig have a web application firewall?"
    Yes. The plugin [`waf`](waf.md) applies the rules of OWASP inside the gateway. It first detects the attacks, then
    blocks them when you decide so.

??? question "Does Soaig run on Kubernetes?"
    Yes, with a [Helm chart](deployment.md#install-the-chart). Its next version will serve the [`Ingress` objects](kubernetes-ingress.md) of the cluster. It also runs with Docker, from [one container and one
    file](getting-started.md#without-a-control-plane).

??? question "Can I use Soaig in production?"
    Not before version 1.0. The versions until then are there to try it and to tell us what is missing. The [roadmap](roadmap.md) shows what comes first.

??? question "Is everything really open source?"
    Yes. The gateway, the control plane, the admin portal and the official plugins are under the Apache
    2.0 license. There is no paid edition with reserved features.

??? question "Is Soaig built on another gateway?"
    No. Soaig has its own code. It runs on OpenResty, which joins NGINX and Lua, and is proven under heavy traffic.

??? question "Do I need a database?"
    Not to serve requests: the gateways have none. PostgreSQL is only needed by the control plane, and the
    standalone mode does without both.

??? question "Which licenses does Soaig bring with it?"
    Soaig is under the Apache 2.0 license. What its programs contain only has permissive licenses, listed in
    [`THIRD_PARTY.md`](https://github.com/soaig-org/soaig-core/blob/main/THIRD_PARTY.md) with the packages of the images. The texts are in
    the images, in `/usr/share/licenses/soaig`.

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
