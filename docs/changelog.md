---
title: "Changelog: what each version brings"
description: "Every version of Soaig, the open source API and AI gateway, with its date and what it improves: new plugins, protection, portal and fixes."
---

# Changelog

What each version of Soaig brings, the newest first. Before you update, read
[what to check](operations.md#update). To know what comes next, see the [roadmap](roadmap.md).

## 0.12.0

*December 30, 2026.* Soaig carries less and serves more: 14 plugins in the image, the others from the marketplace.

**Lighter**

- The image of the gateway keeps [14 essential plugins](marketplace.md). The 23 others, such as `waf`, `oidc` and `llm-proxy`, are installed from
  the marketplace, only when you need them.

**Faster**

- Without a plugin, the gateway serves [16% more requests](performance.md#throughput-and-latency) on one CPU, and 6% more on four.
- HTTPS with a new connection for each request is now faster than in 0.10.0 and 0.11.0.

**New**

- **[Certificates for your clients](operations.md#mutual-tls)**: Soaig signs them for a workspace and revokes them. You no longer need an
  authority of your own. With your own authority, give its revocation list.
- **[Two workspaces compared](portal.md#compare-two-workspaces)**: the portal shows what differs between staging and production.
- **[Production apart](portal.md#tell-production-from-the-rest)**: a workspace says whether it serves production.
- **[Notes](portal.md#leave-a-note)** on services, routes and consumers.
- **[Missing plugins](marketplace.md#install-the-plugins-that-an-update-takes-away)**: one button or one command installs the ones that your
  configurations use. Another one [fills a folder](marketplace.md#without-access-to-the-internet) for a network without Internet.
- **[Smaller answers](plugins/traffic.md#compression)**: the plugin `compression`, in the marketplace, uses gzip, Brotli or Zstandard.
- **[What the cache keeps](plugins/traffic.md#choose-what-to-keep)**: `response-cache` 0.3.0, in the marketplace, has rules by path, header,
  cookie or parameter. It also works with 0.8.0 and later.
- **[Opening hours](plugins/security.md#scheduler)**: the plugin `scheduler`, in the marketplace, closes an API at the hours that you choose. It
  also works with 0.11.0.
- **Marketplace**: a filter by category, a button to update a plugin, and its description.

**Fixed**

- With thousands of clients, `waf` no longer answers 503 as long as its engine keeps up. Beyond what it can inspect, it still does.
- On Kubernetes, a `Gateway` says when its certificate is refused.
- A client that resumes an older TLS session no longer gets `421` again and again once its workspace asks for certificates.

**To know**

- The gateway takes more memory: at its peak, 9 to 14 MB more on one CPU, and 10 to 43 MB more on four.

**To change**

- Install the plugins that you use **before** the update, and change the name of the images: they are now on `ghcr.io/soaig-org`. Docker Hub
  gets no new version. The [steps](operations.md#update) are ready to copy.

[All the notes of 0.12.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.12.0)

## 0.11.0

*December 30, 2026.* Soaig checks who calls, and what they send: certificates, webhooks, requests and AI tools.

**New**

- **[Mutual TLS](operations.md#mutual-tls)**: a workspace only answers to the clients that show a certificate you trust, and a service can
  ask Soaig for one.
- **[Requests checked](plugins/security.md#request-validator)**: `request-validator` compares them with the OpenAPI document of the API, and can
  refuse the ones that do not respect it.
- **[Webhooks checked](plugins/access.md#webhook-signature)**: `webhook-signature` only lets through the ones that GitHub, Stripe or Slack signed.
- **[Tools for each consumer](plugins/ai.md#tool-acl)**: `tool-acl` chooses which MCP tools each one sees and calls.
- **[Sensitive data masked](plugins/ai.md#secret-mask)**: `secret-mask` hides the emails, keys and card numbers before a model receives them.
- **[Gateway API of Kubernetes](kubernetes-ingress.md#gateway-api)**: its first version is now usable, with the Helm chart 0.9.0.
- **Portal**: everyone signed in can [read the marketplace](marketplace.md).

**Lighter**

- The image of the gateway is almost half the size: [25 MB to download](architecture.md#small-on-purpose) instead of 44 MB.

**Safer**

- `llm-proxy` no longer sends the cookies of your clients to the provider.
- `fluent-bit` also masks the headers where `key-auth` and `upstream-auth` read or put a secret.

**Fixed**

- The [Kubernetes controller](kubernetes-ingress.md) always reaches the control plane.
- `correlation-id` sends a single value when the header is repeated, and `agent-guard` accepts a history with unexpected elements.

**To know**

- HTTPS with a new connection for each request is 3.6% slower on one CPU.

**To change**

- Read [what to check before the update](operations.md#update): `cors` now decides alone on the origins, and you do not go back to 0.10.0 with
  mutual TLS on.

[All the notes of 0.11.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.11.0)

## 0.10.0

*December 28, 2026.* Soaig moves your clients to HTTPS, and changes its signing key while the gateways serve.

**New**

- **[Redirects](plugins/traffic.md#redirect)**: the plugin `redirect` sends the clients to another scheme, host or port. One setting moves a whole
  workspace to HTTPS.
- **[HTTP only or HTTPS only](configuration.md#which-route-takes-a-request)**: with `schemes`, a route chooses how the clients may call it.
- **[Headers added](plugins/transformation.md#request-transformer)**: `headers.add` keeps the values that the client sent, and adds yours.
- **[Gateway API of Kubernetes](kubernetes-ingress.md#gateway-api)**: a first version, off by default. Do not rely on it in 0.10.0: see the defect
  below.

**Safer**

- **[A new signing key](deployment.md#change-the-signing-key)**: `soaigctl rotate-signing-key` changes the key that signs the configurations. The
  gateways learn it by themselves.

**Fixed**

- `waf` has its throughput on JSON requests back: about 5% more than in 0.9.0.

**Known defect**

- The Kubernetes controller may [fail to reach the control plane](https://github.com/soaig-org/soaig-core/issues/243). Version 0.11.0 fixes it.

**To change**

- Read [what to check before the update](operations.md#update): the gateways come before what is new.

[All the notes of 0.10.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.10.0)

## 0.9.0

*December 27, 2026.* Soaig connects to the tools that you already have: your identity provider, your SIEM, Splunk and Datadog. It is also
simpler to install.

**New**

- **[OpenID Connect for your APIs](plugins/access.md#oidc)**: the plugin `oidc` checks the tokens of an API, or lets people sign in to a web
  application without any change in it.
- **[Your SIEM](siem.md)**: the attacks, the refused accesses, the sign-ins and the changes go to your security team, in the OCSF format.
- **[Splunk](splunk.md) and [Datadog](datadog.md)**: `http-log` sends them the access log without anything in between, with every error and
  only a share of the successes if you want.
- **[Semantic cache for agents](plugins/ai.md#semantic-cache)**: the final answer of an agent comes back when the same question is asked in
  other words. By default, it only observes.
- **[Prices for the tokens](plugins/traffic.md#token-prices)** of each model, and a [monthly budget for each
  user](plugins/traffic.md#consumer-budget). You write the prices: Soaig ships none.
- **[Two-factor authentication](admin-api.md#two-factor-authentication)** in the portal, with an application or by email. Off by default.
- **[Your own plugins](marketplace.md#try-your-own-plugin)**: an administrator sends one as a file, and chooses the workspaces that may use it.
  A gateway refuses it until you add `uploaded` to its `SOAIG_PLUGINS`.
- **Simpler installation**: a link creates the [first administrator](portal.md#sign-in), and a gateway [joins with a
  token](deployment.md#2-start-a-gateway), without a certificate to copy. On Kubernetes, the Helm chart 0.7.0 also
  [installs a database for a trial](deployment.md#try-it).
- **Portal**: [publish a first API](portal.md#publish-an-api) in a few questions, and see what the tokens of each model cost.

**Safer**

- `soaigctl remove-gateway` [refuses the certificates of a gateway](deployment.md#refuse-a-stolen-gateway) that you no longer trust.
- The control plane limits how many Kubernetes tokens it checks for one address.

**Fixed**

- In the portal, the large numbers have enough room in the forms.

**To change**

- Read [what to check before the update](operations.md#update): the gateways come before the new plugins and options.
- `waf` inspects about 4% fewer JSON requests per second than in 0.8.0, because of a new version of the
  compiler.

[All the notes of 0.9.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.9.0)

## 0.8.0

*December 26, 2026.* Soaig gives each workspace its own certificates, lets your teams sign up by themselves, and brings a controller for the
`Ingress` objects of Kubernetes.

**New**

- **[Kubernetes Ingress](kubernetes-ingress.md)**: a team publishes its API with a standard object, and you add the plugins in Soaig. You
  turn it on with the Helm chart 0.6.0.
- **[Certificates of a workspace](admin-api.md#give-a-certificate-to-a-workspace)**: yours, or the ones that Soaig obtains from Let's Encrypt
  and renews. The private keys are encrypted in the database.
- **[Self-service](admin-api.md#let-people-create-their-own-account)**: the people of the email domains that you choose create their account and
  their workspace. Closed by default.
- **[Conditions in the rules of the WAF](plugins/security.md#combine-several-conditions)**: on the path, the method, the address of the client
  and more, all in one rule.
- **[Cache for a fixed time](plugins/traffic.md#response-cache)**: `force_ttl` keeps an answer for the time that you choose, whatever your API
  says.
- **[Exact paths](configuration.md#which-route-takes-a-request)**: with `path_type: exact`, a route takes one path and nothing under it.
- **[Addresses that always pass](plugins/security.md#geoip)**: `geoip` lets your partners in, whatever their country.
- **Portal**: the [settings in use](portal.md#see-the-settings-in-use) on the control plane and on each gateway, the health of each service in
  the list, a menu that shrinks and a full screen mode.

**Safer**

- The certificates between the gateways and the control plane [renew themselves](deployment.md#with-files-instead-of-tokens), without a restart.
- The [monitoring](monitoring.md) warns you before any certificate expires.
- The portal asks before you turn off a plugin that protects an API.

**Fixed**

- `response-cache` and `llm-cache` tell apart the people that `jwt` accepts without a consumer.
- A new workspace no longer shows the changes and the problems of an earlier one with the same name.

**To change**

- `soaigctl certs` is to run once more, and some points are [to check before the update](operations.md#update).
- In the portal, the page **Quotas** is now called **Token budgets**.

[All the notes of 0.8.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.8.0)

## 0.7.0

*December 25, 2026.* You give an API a monthly budget, you say who to contact about a workspace, and the portal gets a new light theme.

**New**

- **[Budget of an API](plugins/traffic.md#cost-budget)**: once it is spent, Soaig warns you or refuses the calls until the next month.
- **[Manager of a workspace](portal.md#choose-who-to-contact)**: everyone who works there sees who to ask, with a button to write to them.
- **[Rights by workspace](portal.md#users-and-roles)**: chosen in one tab, on the page of a user. You can close one workspace to someone who
  sees all the others.
- **Portal**: a light theme that is light everywhere, the YAML and the `curl` command behind a button **Code**, the clusters next to the
  infrastructure in the menu, and the usual priority of each plugin in its form.
- **Accessibility**: the portal says more to screen readers, and keeps the focus of the keyboard.

**To change**

- `fallbacks` of `llm-proxy` is deprecated and leaves in version 1.0. [Use `providers`](ai-gateway.md#when-a-provider-fails).
- Some points [to check before the update](operations.md#update), above all if you wrote your own plugins.

**Lighter**

- The gateway stops the engine of the WAF and the one of `data-mapper` when nothing uses them any more.

[All the notes of 0.7.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.7.0)

## 0.6.0

*December 24, 2026.* You install plugins from the portal, hold during an attack, and show the state of your APIs to your customers.

**New**

- **[Marketplace](marketplace.md)**: an administrator installs a plugin, or changes its version, on every gateway without a restart.
- **[Under attack](plugins/security.md#under-attack)**: the clients with a key pass as usual, the others are slowed down or refused. The mode
  stops by itself.
- **[Status page](monitoring.md#publish-a-status-page)**: a public page with the state of the services that you choose, over 30 days.
- **Portal**: [who receives the problems by email](portal.md#receive-the-problems-by-email), and tokens that [only
  watch](monitoring.md#create-a-token-that-only-watches), for an AI agent. It asks before unsaved changes are lost.

**Faster**

- On one CPU, answers of 64 KB go 2.3 times faster and those of 1 MB 2.7 times. With the access log, the gateway serves 30% more requests.
- `jwt` checks the signature of a token once: 50 to 60% more requests when a client sends the same one again.
- In exchange, small answers are 4 to 7% slower.

**Fixed**

- The engine of the [WAF](waf.md) takes about 70 MB of memory at most in our measurements, whatever the number of connections.
- An answer with more than 4 KB of headers, such as large cookies, no longer gives a 502.
- An address that DNS does not know no longer slows down the requests while another one works.
- `jwt` keeps serving while the issuer does not answer.

[All the notes of 0.6.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.6.0)

## 0.5.0

*December 24, 2026.* One plugin makes Soaig the gateway of your AI models. It also stops floods and repeated attacks, and tells what each
call costs.

**New**

- **AI models**: [`llm-proxy`](plugins/ai.md#llm-proxy) brings its own paths, and another provider answers when the first one fails.
  [`llm-cache`](plugins/ai.md#llm-cache) gives an answer again without paying for it twice.
- **Protection**: [bans](plugins/security.md#ban), a [limit of the requests in progress](plugins/traffic.md#connection-limiting) and
  [countries](plugins/security.md#geoip).
- **Traffic**: [JSON changed by filters of jq](plugins/transformation.md#data-mapper), [answers kept in
  memory](plugins/traffic.md#response-cache), [accounts of a SaaS](plugins/access.md#upstream-auth) and [a price for each
  call](plugins/traffic.md#pricing).
- **Administration**: a switch for each service and route, the [order of the plugins](plugins/order.md), and the [plugins of each
  workspace](admin-api.md#choose-the-plugins-of-a-workspace).
- **Monitoring**: Soaig [finds the problems](monitoring.md) and tells you by email, in Prometheus or through your AI agent.

**Faster**

- The [WAF](performance.md#the-impact-of-the-waf) has a new engine, in Rust, that only starts when a route uses it.
- The image of the gateway is [about half the size](architecture.md#small-on-purpose).

**Fixed**

- The plugins that send logs and traces no longer lose entries under heavy traffic, or when their receiver is away for a few seconds.

[All the notes of 0.5.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.5.0)

## 0.4.0

*December 23, 2026.* The gateway stops attacks before they reach your APIs, and relays gRPC services.

**New**

- **Web application firewall**: the plugin [`waf`](plugins/security.md#waf) detects attacks with the rules of OWASP, then blocks them when
  you decide. The portal shows [what it finds](portal.md#read-what-the-waf-finds).
- **[gRPC services](operations.md#grpc-services)**, streams included.
- **[Hosts reserved for a workspace](admin-api.md#reserve-hosts-for-a-workspace)**: another team cannot take them.
- **Gateways that need care**: the portal and Prometheus show the ones that are out of date, and [the ones that are
  full](operations.md#watch-the-load).
- **Portal**: a summary of the workspaces, and an editor for their YAML that shows the errors.

**Fixed**

- `X-Forwarded-Port` holds the port that the client called.
- The gateway only relays the header `Upgrade` for WebSocket, which makes it safer.

[All the notes of 0.4.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.4.0)

## 0.3.0

*December 22, 2026.* The first AI features arrive, and one control plane can serve several projects.

**New**

- **[LLM gateway](ai-gateway.md#llm-gateway)**: calls to OpenAI, Anthropic or a compatible service with a key that stays in the gateway, and
  an amount of tokens for each consumer.
- **[Your APIs as tools for AI agents](ai-gateway.md#exposing-an-api-in-one-click)**, over MCP, with answers shown as a table in the chat
  applications that support [MCP Apps](ai-gateway.md#mcp-apps).
- **[Clusters](deployment.md#separate-the-projects)**: the gateways of a project only receive its workspaces.
- **[Single sign-on](admin-api.md#single-sign-on)** to the portal, with the accounts of your company.
- **[Timeouts and retries](operations.md#timeouts-and-retries)** for each route.
- **Portal**: a map of the infrastructure, and a page to offer a service to AI agents.

[All the notes of 0.3.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.3.0)

## 0.2.0

*December 22, 2026.* You manage the gateways from a portal, and Soaig runs in Kubernetes.

**New**

- **[Admin portal](portal.md)**, in the image of the control plane.
- **[Users](admin-api.md#users-and-roles)**, with a role in each workspace, and an audit log of every change.
- **Plugins** `mock`, to answer in place of an API, and `fluent-bit`, to send the logs to Fluent Bit.
- **[Largest body](operations.md#largest-request-body)** for each service.
- **Kubernetes** identifies its gateways, without certificates to distribute.

**Fixed**

- A request that names two hosts is refused. This makes the gateway safer.
- The quotas shared through Redis or Valkey stay exact when a request is refused, or when Redis fails.

[All the notes of 0.2.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.2.0)

## 0.1.0

*December 21, 2026.* The first version: an API gateway on OpenResty and Lua, with a control plane in Go.

**New**

- **13 plugins**: API keys, JWT, groups, quotas, CORS, transformations, logs, metrics and traces.
- **[Health checks](operations.md#health-checks)**, [certificates by host](operations.md#https), and quotas shared through Redis or Valkey.
- **[Admin API](admin-api.md)**, workspaces and declarative files.
- **Gateways that keep serving** without control plane or database.

[All the notes of 0.1.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.1.0)
