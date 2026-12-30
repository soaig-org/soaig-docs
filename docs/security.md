---
title: "API gateway, secure by design: encryption and mTLS"
description: "Soaig is secure by design: TLS 1.3 and mTLS between its parts, post-quantum key exchange, signed configuration and images. And its limits."
---

# Security by design

A gateway sees all the traffic of your APIs. Its protection is part of the architecture, and encryption comes first.

<!-- diagram: encryption -->

## Encryption, link by link

| Link | Encryption | Who proves who they are |
| --- | --- | --- |
| Gateway and control plane | **Always on**: TLS 1.3 only. No setting turns it off | Both, with a certificate (mTLS). In Kubernetes, a pod can use its account instead |
| Clients and gateway | TLS 1.3 or 1.2, once you [give a certificate](operations.md#https). 1.0 and 1.1 are always refused | The gateway, with your certificate. Your clients too, with [mutual TLS](operations.md#mutual-tls) |
| Gateway and your APIs | TLS 1.3 or 1.2, with `protocol: https` | Your API. A certificate that is not valid is refused, and no setting turns this off. The gateway too, with [mutual TLS](operations.md#mutual-tls) |
| Gateway and Redis | TLS with an address in `rediss://` | Redis, with its certificate |
| Control plane and PostgreSQL | TLS, with `sslmode=verify-full` in the address | PostgreSQL, with its certificate |

The Admin API and the portal speak plain HTTP: [put a TLS proxy in front of them](deployment.md). For programs,
[`SOAIG_ADMIN_TLS_LISTEN`](settings.md#to-start) opens a second port in HTTPS, with the certificate that the gateways check.

### Certificates that renew themselves

- **Between the gateways and the control plane**, each certificate is [renewed at half of its life](deployment.md#with-files-instead-of-tokens),
  without a restart.
- **For your clients**, Soaig can obtain the certificates from [Let's Encrypt](admin-api.md#lets-encrypt) and renew them in time.
- **Before any certificate expires**, the [monitoring](monitoring.md) warns you.

### Post-quantum key exchange

An attacker can record your traffic today, and decrypt it the day a quantum computer allows it. In TLS 1.3, Soaig agrees on the keys with
`X25519MLKEM768`, which joins a usual exchange with one made to resist these computers. There is nothing to set up: recent clients
use it, and the others keep the usual exchange.

It also protects the link between the gateway and the control plane. The certificates themselves still use the usual signatures.

To see it on your gateway, with OpenSSL 3.5 or later:

```bash
openssl s_client -connect api.example.com:443 < /dev/null | grep group
```

```text
Negotiated TLS1.3 group: X25519MLKEM768
```

### Modern ciphers only

Every cipher accepted from the clients has forward secrecy: a private key stolen tomorrow does not open the traffic of today. The gateway does
not start with a weaker one. You can [accept TLS 1.3 only, or choose the ciphers](operations.md#versions-and-ciphers-of-tls).

## An intruder does not go far

- **Separated planes**: the gateways exposed to the internet never serve the Admin API.
- **Gateways call, they are not called**: each one opens its connection to the control plane.
- **Signed configuration**: a gateway refuses a configuration whose signature is not valid, even from its control plane. You can
  [change the signing key](deployment.md#change-the-signing-key) while the gateways serve. Installed plugins have a signature of their own.
- **Stolen gateways refused**: once its certificate is [revoked](deployment.md#refuse-a-stolen-gateway), a gateway is cut off within 20
  seconds.
- **Projects kept apart**: the gateways of a [cluster](deployment.md#separate-the-projects) only receive its workspaces. An administrator
  can [reserve hosts](admin-api.md#reserve-hosts-for-a-workspace) for a workspace.
- **No root**: the containers run without root privileges, and accept a read-only file system. The [Helm
  chart](deployment.md#in-the-kubernetes-cluster-of-the-project) sets it for you.

## Secrets stay secret

- **Private keys are encrypted**: the ones of the [certificates of a workspace](admin-api.md#give-a-certificate-to-a-workspace) are in the
  database with AES-256-GCM. The key that opens them is a file kept apart: a stolen copy of the database reveals none. No answer of the
  Admin API gives them.
- **Or they never leave the gateway**, when you give your certificates [as files](operations.md#https).
- **The keys of LLM providers and of SaaS accounts stay there too**: they are files of the gateway, never in the configuration.
- **Only hashes are stored** for API keys, tokens and passwords. A token is shown once, and its `soaig_` prefix lets secret scanners spot
  it in a repository.

## Everyone at their place

- **Roles**: each person reads or changes only [their workspaces](admin-api.md). Removing a right applies at once.
- **Your accounts**: people can sign in with [OpenID Connect](admin-api.md#single-sign-on), or with a password and
  [a second factor](admin-api.md#two-factor-authentication).
- **Audit log**: each change of configuration is recorded with its author. The API can neither change it nor erase it.

## Attacks stopped at the door

A [web application firewall](waf.md) with the rules of OWASP, [bans](plugins/security.md#ban), [quotas](plugins/traffic.md#rate-limiting)
and a mode [under attack](plugins/security.md#under-attack). They are plugins: you choose where they run.

## From the code to your servers

- **Signed images**, with cosign, published with the list of what they contain (SBOM) and the proof of their origin.
  [Read the SBOM with one command](ciso.md#know-what-the-software-is-made-of).
- **Scanned every day**: the published images are searched for high and critical vulnerabilities that have a fix.
- **Checked at each change**: known vulnerabilities of the Go code, new dependencies, and secrets left in a commit.
- **Open source**: anyone can read [the code](https://github.com/soaig-org/soaig-core) and the
  [reasons of each choice](https://github.com/soaig-org/soaig-core/tree/main/docs/adr).

## Known limits

**No external audit.** No third party has audited Soaig, and it is not ready for production before version 1.0.

**Secrets in the configuration.** A secret written in the settings of a plugin, such as an `Authorization` header for
`http-log`, is stored as it is. Anyone who can read the configuration can read it. Give these secrets the smallest rights
you can. Later, a configuration will point to a vault instead.

**The folder of the control plane is precious.** It holds the key that creates gateways and the one that opens the private keys of the
workspaces. Protect it, and keep a copy in a safe place.

**Workspaces share the routes.** Until an administrator
[reserves hosts for a workspace](admin-api.md#reserve-hosts-for-a-workspace), an `editor` can create a route that takes the
traffic of another one on the same gateways. Give a list of hosts to every workspace, or put the projects in
[clusters](deployment.md#separate-the-projects).

**Plugins are not isolated.**
LuaJIT does not isolate the memory of plugins from each other. A restricted environment prevents
accidents, not hostile code: a plugin loaded in the gateway must be trusted.

**The status port has no password.** Port 8100 of the gateway gives its state and its metrics: keep it on a private network.

## Reporting a vulnerability

Please do not open a public issue. Use the
[private report of soaig-core](https://github.com/soaig-org/soaig-core/security/advisories/new) on GitHub.
