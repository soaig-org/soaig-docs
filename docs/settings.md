---
title: "Settings of the gateway and control plane"
description: "Every environment variable of the Soaig gateway and of its control plane, with the default value and the page that explains it."
---

# Settings

The containers read these environment variables when they start. Only a few are required: the others have a default that suits most
installations. What concerns your APIs is not here, but in the [configuration](configuration.md).

## Gateway

### Where its configuration comes from

| Variable | Default | Meaning |
| --- | --- | --- |
| `SOAIG_CONTROL_PLANE` | none | Address of the [control plane](deployment.md#central-control-plane), such as `control-plane:8005` |
| `SOAIG_CONFIG` | none | A file, to run [without control plane](deployment.md#without-control-plane) |
| `SOAIG_REPORT_PERIOD` | `5s` | Time between two reports to the control plane, from `1s` to `60s`. A shorter one refreshes the [portal](portal.md) sooner, a longer one spares a slow network or the database of a large fleet. Each gateway can have its own |
| `SOAIG_CLUSTER` | none | [Cluster](deployment.md#separate-the-projects) of this gateway. Its certificate or its service account must prove it. Not needed with a token |
| `SOAIG_JOIN_TOKEN` | none | [Token](deployment.md#2-start-a-gateway) that gives the gateway its certificate, when it has none |
| `SOAIG_JOIN_TOKEN_FILE` | none | File that holds this token, written by the control plane of the same machine |
| `SOAIG_TLS_DIR` | `/etc/soaig/tls` | Folder of its certificates for the control plane, without a token |
| `SOAIG_TOKEN_FILE` | none | Token of the Kubernetes pod, in place of a certificate. The Helm chart sets it |

Give one of the first two.

### HTTPS and network

| Variable | Default | Meaning |
| --- | --- | --- |
| `SOAIG_HTTP_PORT` | `8000` | Port for HTTP |
| `SOAIG_HTTPS_PORT` | `8443` | Port for HTTPS |
| `SOAIG_HTTPS` | `on` with a default certificate, else `off` | [Opens the port for HTTPS](operations.md#https) |
| `SOAIG_STATUS_PORT` | `8100` | Port of `/health`, `/ready`, `/status` and `/metrics`. Keep it private |
| `SOAIG_TLS_CERTIFICATE`, `SOAIG_TLS_KEY` | none | Files of the [default certificate](operations.md#https) |
| `SOAIG_CERTIFICATES_DIR` | none | Folder of the [certificates by host](operations.md#https) |
| `SOAIG_TLS_MIN_VERSION` | `1.2` | [Oldest version of TLS](operations.md#versions-and-ciphers-of-tls) for the clients |
| `SOAIG_TLS_CIPHERS` | the "intermediate" ones | [Ciphers](operations.md#versions-and-ciphers-of-tls) that the clients may use |
| `SOAIG_TLS_GROUPS` | the hybrids with ML-KEM, then the usual curves | [Groups of the key exchange](operations.md#versions-and-ciphers-of-tls) that the clients may use |
| `SOAIG_TRUSTED_PROXIES` | none | [Load balancers](operations.md#behind-a-load-balancer) whose `X-Forwarded-For` and `X-Forwarded-Proto` are believed |

### Plugins

| Variable | Default | Meaning |
| --- | --- | --- |
| `SOAIG_PLUGINS` | `bundled,installed` | Plugins that may run: the ones of the image, the ones of the [marketplace](marketplace.md), the ones that an administrator [sent as a file](marketplace.md#try-your-own-plugin) with `uploaded`, or [names](architecture.md#small-on-purpose) |
| `SOAIG_MARKETPLACE_KEYS` | none | Public keys of [other marketplaces](marketplace.md#use-another-catalog), separated by commas |
| `SOAIG_SECRETS_DIR` | none | Folder of the [keys for other services](ai-gateway.md#your-first-model-behind-soaig): `<workspace>/<name>`. Also the certificates of [mutual TLS](operations.md#mutual-tls) |
| `SOAIG_REDIS_URL` | none | Redis or Valkey, for what [several gateways share](operations.md#quotas-shared-between-gateways) |
| `SOAIG_GEOIP_DATABASE` | the one of the installed plugin | Countries of the addresses, for [`geoip`](plugins/security.md#geoip), in the MaxMind DB format |
| `SOAIG_CACHE_SIZE` | `64m` | Memory for the answers that [`response-cache`](plugins/traffic.md#response-cache), [`llm-cache`](plugins/ai.md#llm-cache) and [`semantic-cache`](plugins/ai.md#semantic-cache) keep |

### Load and logs

| Variable | Default | Meaning |
| --- | --- | --- |
| `SOAIG_WORKERS` | `auto` | [Worker processes](operations.md#watch-the-load), one for each CPU. Set it when the container has a CPU limit |
| `SOAIG_WORKER_CONNECTIONS` | `16384` | Connections that each worker can hold, with clients and with your APIs |
| `SOAIG_UPSTREAM_KEEPALIVE` | `1024` | Idle connections to your APIs that each worker keeps |
| `SOAIG_MAX_BODY_SIZE` | `10m` | [Largest request body](operations.md#largest-request-body) of a service that has no limit of its own |
| `SOAIG_BODY_SIZE_CEILING` | `100m` | Largest limit that a service can have |
| `SOAIG_COUNTERS_SIZE` | `64m` | Memory for the counters, such as those of the quotas |
| `SOAIG_METRICS_SIZE` | `16m` | Memory for the [metrics](plugins/observability.md#prometheus) |
| `SOAIG_ACCESS_LOG` | `on` | Access log in JSON on the standard output. `off` stops it |
| `SOAIG_LOG_LEVEL` | `notice` | Least serious messages of the error log: `debug`, `info`, `notice`, `warn`, `error` or `crit` |

## Control plane

### To start

| Variable | Default | Meaning |
| --- | --- | --- |
| `SOAIG_DATABASE_URL` | **required** | Address of PostgreSQL |
| `SOAIG_ADMIN_TOKEN` | none | A token with every right, 32 characters or more, for scripts. People [create their account with a link](getting-started.md#2-create-your-account) |
| `SOAIG_TLS_DIR` | `/etc/soaig/tls` | Folder of its keys, created at the first start. Save it with the database |
| `SOAIG_JOIN_TOKEN_FILE` | none | File where it writes a token for the gateways of the same machine. Whoever reads it can add a gateway |
| `SOAIG_ADMIN_LISTEN` | `:8001` | Address and port of the Admin API and of the portal |
| `SOAIG_ADMIN_TLS_LISTEN` | none | A second port of the Admin API, in HTTPS, such as `:8443`, for the programs that trust the authority of the gateways. The Helm chart sets it for the [`Ingress` objects](kubernetes-ingress.md) |
| `SOAIG_SYNC_LISTEN` | `:8005` | Address and port for the gateways |
| `SOAIG_KUBERNETES_SERVICE_ACCOUNTS` | none | Accounts whose pods connect without a certificate, such as `soaig:soaig-gateway`. The Helm chart sets it |
| `SOAIG_KUBERNETES_WORKSPACES` | none | Workspace that a Kubernetes account fills with [`Ingress` objects](kubernetes-ingress.md), such as `soaig:soaig-ingress=kubernetes`. The Helm chart sets it |

### Who can sign in

| Variable | Default | Meaning |
| --- | --- | --- |
| `SOAIG_ADMIN_ALLOWED_IPS` | everyone | Addresses that may reach the Admin API and the portal, such as `10.0.0.0/8,192.0.2.7` |
| `SOAIG_ADMIN_TRUSTED_PROXIES` | none | Proxies in front of the Admin API, whose `X-Forwarded-For` and `X-Forwarded-Proto` are believed |
| `SOAIG_PUBLIC_URL` | none | Address of the control plane in the browsers, in HTTPS. Required with an identity provider, and to [let people create their account](admin-api.md#let-people-create-their-own-account) |
| `SOAIG_OIDC_ISSUER` | none | Provider of the [single sign-on](admin-api.md#single-sign-on) |
| `SOAIG_OIDC_CLIENT_ID`, `SOAIG_OIDC_CLIENT_SECRET` | none | What the provider gave you for Soaig |
| `SOAIG_OIDC_NAME` | `SSO` | Name on the button of the portal |
| `SOAIG_OIDC_GROUPS_CLAIM` | `groups` | Field of the identity token that lists the groups |
| `SOAIG_SESSION_HOURS` | `12` | Hours after which a [session of the portal](portal.md#sign-in) ends, 168 at most |
| `SOAIG_SESSION_IDLE_MINUTES` | `30` | Minutes without activity after which a session of the portal ends, 5 or more, or `off` |
| `SOAIG_ADMIN_HTTPS_ONLY` | `on` | Refuses the sign-in from a browser in HTTP, except on `localhost`. The scripts do not change |
| `SOAIG_ADMIN_HSTS` | `on` | Tells the browsers that came in HTTPS to refuse HTTP for a year, on every port of this host. Behind a proxy, it needs `SOAIG_ADMIN_TRUSTED_PROXIES`. If your APIs use HTTP under the same name, turn it `off` before the first visit in HTTPS: a browser keeps the rule for a year |

### What it does

| Variable | Default | Meaning |
| --- | --- | --- |
| `SOAIG_PORTAL` | `on` | The [admin portal](portal.md). `off` disables it |
| `SOAIG_PLUGINS_DIR` | none | Schemas of [your own plugins](plugins.md#writing-a-plugin). Give it the same ones as the gateways |
| `SOAIG_MARKETPLACE` | the one of Soaig | [Catalog of plugins](marketplace.md#use-another-catalog): an address or a folder. `off` installs nothing |
| `SOAIG_MARKETPLACE_KEYS` | none | Public keys of other marketplaces, the same as on the gateways |
| `SOAIG_ACME_DIRECTORY` | the one of Let's Encrypt | Address of the authority that signs the [automatic certificates](admin-api.md#lets-encrypt). Never called without them |
| `SOAIG_UPDATE_CHECK` | `on` | Asks GitHub once a day for [the last release](operations.md#update). `off` never asks |
| `SOAIG_AUDIT_RETENTION_DAYS` | `365` | Days after which an entry leaves the audit log for good, 7 or more. `off` keeps everything |

### Monitoring and email

| Variable | Default | Meaning |
| --- | --- | --- |
| `SOAIG_MONITORING` | `off` | [Looks for problems](monitoring.md) every 10 seconds |
| `SOAIG_MCP` | `off` | Opens `/mcp` to [your AI agent](monitoring.md#ask-your-ai-agent), to read only. Also turns the monitoring on |
| `SOAIG_SMTP_SERVER` | none | Server that [sends the emails](monitoring.md#receive-an-email), such as `smtp.example.com:587`. Also turns the monitoring on |
| `SOAIG_SMTP_FROM` | none | Address that sends them. Required with a server |
| `SOAIG_SMTP_USERNAME`, `SOAIG_SMTP_PASSWORD` | none | Account on this server, if it asks for one |
| `SOAIG_SMTP_TLS` | `on` | `off` accepts a server without TLS, and no password |
| `SOAIG_SIEM_URL` | none | Address that receives the [security events](siem.md#from-the-control-plane). Also turns the monitoring on |
| `SOAIG_SIEM_FORMAT` | `json` | `json`, `splunk` or `datadog` |
| `SOAIG_SIEM_TOKEN` | none | Token of the receiver |
| `SOAIG_SIEM_HEADER_NAME`, `SOAIG_SIEM_SCHEME` | the ones of the format | Header of the token, and word before it |

!!! warning "Two ports to keep private"
    The Admin API and the portal (8001) and the status port of the gateway (8100) must not be reachable from the internet.
