---
title: "Soaig and the other open source API gateways"
description: "Soaig next to Kong, Apache APISIX, Traefik, Tyk, Higress and the AI gateways: what each open source version includes, and a benchmark you can run again."
---

# Soaig and the other gateways

Many gateways have an open source version and a paid one. This page compares **what you get for free**: the features of each
open source version, then [their speed](#benchmark) on the same machine.

We write Soaig, so read this page with that in mind. Each answer about another product comes from its own documentation or its
source code, on December 24, 2026, and the [sources](#sources) are at the end. Something is wrong or out of date?
[Tell us](https://github.com/soaig-org/soaig-docs/issues).

## In short

- **Soaig includes the administration**: portal, users with roles, single sign-on and audit log are in the free version, next to a
  WAF, an LLM gateway and MCP. In the four API gateways below, the roles and the single sign-on of the interface are paid or missing.
- **Apache APISIX is the closest** for the features of the gateway itself. It has more plugins than Soaig, OpenID Connect for your
  APIs included.
- **Soaig is young.** It will not be ready for production before [version 1.0](roadmap.md). The others are used in production today.

## API gateways

**Paid** means that the feature exists, but not in the open source version. **No** means that we did not find it.

### The basics

| | Soaig | Kong | Apache APISIX | Traefik Proxy | Tyk Gateway |
| --- | --- | --- | --- | --- | --- |
| License | Apache 2.0 | Apache 2.0 | Apache 2.0 | MIT | MPL 2.0 |
| Newest open source version | 0.7.0 | 3.9.5 | 3.21.0 | 3.8.3 | 5.17.0 |
| Ready for production | No, from 1.0 | Yes | Yes | Yes | Yes |
| Commercial support | No | With the paid version | From other companies | Yes | Yes |
| Runs from a file alone | Yes | Yes | Yes | Yes | No, needs Redis |
| Database of the administration | PostgreSQL | PostgreSQL | etcd | None | Redis |

Kong still corrects its version 3.9, but the versions from 3.10 only exist in its paid edition.

### Administration

| | Soaig | Kong | Apache APISIX | Traefik Proxy | Tyk Gateway |
| --- | --- | --- | --- | --- | --- |
| Web interface to change the configuration | Yes | Yes | Yes | No, it only shows it | Paid |
| Users with roles | Yes | Paid | No | No | Paid |
| Single sign-on to the interface | Yes | Paid | No | No | Paid |
| A separate space for each team | Yes | Paid | No | No | Paid |
| Kubernetes | Ingress controller | Ingress controller | Ingress controller | Ingress controller | Helm chart, paid operator |

### Security and traffic

| | Soaig | Kong | Apache APISIX | Traefik Proxy | Tyk Gateway |
| --- | --- | --- | --- | --- | --- |
| API keys | Yes | Yes | Yes | Paid | Yes |
| JWT | Yes | Yes | Yes | Paid | Yes |
| OpenID Connect for your APIs | No, planned | Paid | Yes | Paid | Yes, deprecated in favor of JWT |
| Rate limiting shared between gateways | Yes | Yes | Yes | Yes | Yes |
| WAF with the rules of OWASP | Yes | No | Yes | Paid | No |
| Response cache | Yes | Yes | Yes | Paid | Yes |
| Automatic certificates (ACME) | No, planned | Yes | No | Yes | No |
| TCP services | No, planned | Yes | Yes | Yes | Yes |
| Languages of the plugins | Lua | Lua, Go, JavaScript, Python | Lua, Wasm, others by a runner | Go, Wasm | Go, JavaScript, Python, gRPC |

### AI

| | Soaig | Kong | Apache APISIX | Traefik Proxy | Tyk Gateway |
| --- | --- | --- | --- | --- | --- |
| Calls to LLM providers | Yes | Yes | Yes | Paid | In another product, open source |
| Limits in tokens | Yes | Paid | Yes | No | In another product, open source |
| REST API offered as an MCP server | Yes | Paid | Yes | No | Paid |

## AI gateways

These projects start from the models and the agents. If you only need a door to LLM providers, look at them first: they know many
more providers than Soaig, which speaks the format of [OpenAI and Anthropic](ai-gateway.md#llm-gateway).

| | Soaig | Higress | LiteLLM | Bifrost | agentgateway |
| --- | --- | --- | --- | --- | --- |
| License | Apache 2.0 | Apache 2.0 | MIT, except a paid part | Apache 2.0, except a paid version | Apache 2.0 |
| Made for | APIs and AI | APIs and AI | AI | AI | AI agents, and APIs |
| Web interface | Yes | Yes | Yes | Yes | Yes |
| Budgets or quotas of tokens | Yes | Yes | Yes | Yes | Yes |
| REST API offered as an MCP server | Yes | Yes | Yes | Yes, beta | Yes |
| Roles for the users of the interface | Yes | No | Paid | Paid | By rules that you write |
| Single sign-on to the interface | Yes | No | Up to 5 users, then paid | Paid | Yes |
| WAF with the rules of OWASP | Yes | Yes | No | No | No |

[Higress](https://higress.ai/en/), born at Alibaba and now a project of the CNCF, has the same ambition as Soaig: one gateway for the APIs and for AI. It
is built on Envoy and Istio, with plugins in Wasm.

## Benchmark

We put the same work on five gateways: 100 routes to the same small API, then a quota, then a quota and an API key. Here is the simplest
case:

<!-- diagram: comparison -->

On one CPU, with 64 connections:

| | Soaig | Kong | Apache APISIX | Traefik Proxy | Tyk Gateway |
| --- | --- | --- | --- | --- | --- |
| No plugin, requests/s | 62,641 | 52,582 | 52,233 | 33,886 | 17,468 |
| No plugin, p99 | 1.5 ms | 2.6 ms | 2.2 ms | 6.1 ms | 10.7 ms |
| Rate limiting, requests/s | 56,527 | 20,979 | 33,877 | 33,079 | 15,474 |
| Rate limiting, p99 | 1.7 ms | 11.1 ms | 3.7 ms | 6.1 ms | 11.9 ms |
| Rate limiting, API key, requests/s | 55,123 | 18,289 | 31,345 | Paid | 7,912 |
| Rate limiting, API key, p99 | 1.8 ms | 12.1 ms | 4.1 ms | Paid | 20.8 ms |

On four CPUs, with 256 connections:

| | Soaig | Kong | Apache APISIX | Traefik Proxy | Tyk Gateway |
| --- | --- | --- | --- | --- | --- |
| No plugin, requests/s | 137,730 | 117,213 | 116,894 | 84,868 | 52,251 |
| No plugin, p99 | 2.9 ms | 3.9 ms | 4.3 ms | 8.2 ms | 14.1 ms |
| Rate limiting, requests/s | 128,224 | 59,510 | 88,906 | 82,974 | 47,480 |
| Rate limiting, p99 | 3.7 ms | 14.4 ms | 6.2 ms | 8.4 ms | 15.6 ms |
| Rate limiting, API key, requests/s | 121,779 | 55,084 | 83,622 | Paid | 26,142 |
| Rate limiting, API key, p99 | 3.1 ms | 14.9 ms | 7.0 ms | Paid | 26.2 ms |

The p99 is the time under which 99% of the requests are answered, with a gateway at full load: it is mostly waiting time. Traefik has no
API keys in its open source version, so it has no result in the last case.

### Read these numbers with care

- **We wrote Soaig and this benchmark**, and we know Soaig better than the others. They keep their default settings, except for the
  number of workers, the access log and the upstream connections of Tyk. An expert of each one could do better.
- **A gateway is rarely the limit.** The answers of the test are tiny and come at once. With a real API that answers in 50 ms, the five
  gateways would feel the same.
- **This is one kind of request.** HTTPS, large answers, HTTP/2, the WAF and the AI features are not compared. The AI gateways and Higress are
  not measured.
- **The rounds of Kong with a quota vary**, by 29% on one CPU without the key and by 18% with it. The others differ by less than 9%.
- The numbers of [Performance](performance.md) come from other versions and other days: do not mix the two pages.

Median of 3 rounds of 10 seconds on December 24, 2026: the lines show the round with the median throughput. No error, and each gateway used at least 98% of the
CPUs that it was given. Mac mini with an Apple M5 Pro, Docker Desktop 4.102.0 with 15 CPUs and 8.3 GB, Linux arm64. The gateway, the API
and the load generator have separate CPUs on the same machine. Published images of the versions above, over HTTP, access logs off, quotas
counted on the node.

### Run it again

Docker is the only requirement. The [scripts](https://github.com/soaig-org/soaig-core/tree/main/bench) write the configuration of each
gateway. If a setting is unfair to one of them, [open an issue](https://github.com/soaig-org/soaig-core/issues).

```bash
git clone https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/bench.Dockerfile -t soaig-bench .
export SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.6.0
bench/compare.sh 10 3
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 CONNECTIONS=256 bench/compare.sh 10 3
```

## Which one to choose

- **You need a gateway in production today**: choose one of the others. Soaig is there to try.
- **You route the traffic of containers or of Kubernetes, with automatic certificates**: Traefik does it well.
- **You want many plugins and a large community, for free**: look at Apache APISIX, or at Higress if your needs start with AI.
- **You need a contract with a support team**: Kong, Tyk and Traefik sell one.
- **You want APIs, AI, security and the administration of several teams in one small open source product**: that is what
  Soaig is made for. [Try it](getting-started.md), and tell us what is missing.

## Sources

| Product | Where we looked |
| --- | --- |
| Kong | [Source code and plugins of 3.9.5](https://github.com/Kong/kong/tree/3.9.5/kong/plugins), [Kong Manager OSS](https://github.com/Kong/kong-manager), pages of [RBAC](https://developer.konghq.com/how-to/enable-rbac-with-admin-api/), [workspaces](https://developer.konghq.com/gateway/entities/workspace/), [OpenID Connect](https://developer.konghq.com/plugins/openid-connect/), [token limits](https://developer.konghq.com/plugins/ai-rate-limiting-advanced/) and [MCP](https://developer.konghq.com/plugins/ai-mcp-proxy/) |
| Apache APISIX | [Source code and plugins of 3.21.0](https://github.com/apache/apisix/tree/3.21.0/apisix/plugins), [its dashboard](https://github.com/apache/apisix-dashboard), [comparison with API7](https://api7.ai/apisix-vs-api7), written by the company behind the paid version |
| Traefik | [Features of each product](https://doc.traefik.io/traefik/features/), [rate limiting](https://doc.traefik.io/traefik/reference/routing-configuration/http/middlewares/ratelimit/) |
| Tyk | [Open source gateway](https://tyk.io/tyk-oss-gateway/), [source code](https://github.com/TykTechnologies/tyk/tree/v5.17.0), [users of its dashboard](https://tyk.io/docs/tyk-dashboard/rbac/), [API to MCP](https://tyk.io/docs/ai-management/mcps/api-to-mcp), [AI Studio](https://github.com/TykTechnologies/ai-studio) |
| Higress | [Source code and plugins](https://github.com/alibaba/higress/tree/v2.2.8/plugins), [its console](https://github.com/higress-group/higress-console) |
| LiteLLM | [Paid features](https://docs.litellm.ai/docs/enterprise), [MCP from OpenAPI](https://docs.litellm.ai/docs/mcp_openapi) |
| Bifrost | [Source code and documentation](https://github.com/maximhq/bifrost/tree/main/docs), [paid version](https://docs.getbifrost.ai/enterprise/overview) |
| agentgateway | [Source code and examples](https://github.com/agentgateway/agentgateway/tree/v1.8.1/examples) |

The names and the brands belong to their owners. None of these projects took part in this page.
