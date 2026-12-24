---
title: "API gateway security: mTLS, signed images"
description: "Security of Soaig: separated planes, mTLS, hashed tokens, signed images, and how to report a vulnerability."
---

# Security

!!! note "Design goals"
    The measures below are acceptance criteria of v1.0. Vaults are not built yet, and
    nothing has been audited by a third party.

## By design

- **Separated planes**: the gateways exposed to the internet never serve the Admin API.
- **Gateways call, they are not called**: each one opens its connection to the control plane, over mTLS
  with its own certificate. No administration port is opened on it.
- **Stolen gateways refused**: once its certificate is [revoked](deployment.md#refuse-a-stolen-gateway), a gateway receives
  nothing more.
- **Signed configuration**: a gateway refuses a snapshot whose signature is not valid.
- **Tokens shown once**: only the hash of an API token is stored. Its `soaig_` prefix lets secret
  scanners spot it in a repository.
- **Projects kept apart**: the gateways of a [cluster](deployment.md#separate-the-projects) only receive its workspaces,
  and a certificate or a Kubernetes account proves their name.
- **Reserved hosts**: an administrator [chooses the hosts of a workspace](admin-api.md#reserve-hosts-for-a-workspace), and
  the routes of the others cannot use them.
- **Keys of LLM providers and of SaaS accounts in files**: they stay in the gateway, never in the configuration.
- **Audit log**: each change of configuration is recorded with its author.

## Delivery

The release workflow signs the images with cosign, and publishes them with their SBOM and their provenance.
Dependencies are pinned and updated by Dependabot. Containers run without root privileges, and accept a read-only
file system.

## Known limits

**Secrets in the configuration.** A secret written in the settings of a plugin, such as an `Authorization` header for
`http-log`, is stored as it is. Anyone who can read the configuration can read it. Give these secrets the smallest rights
you can. Later, a configuration will point to a vault instead.

**Workspaces share the routes.** Until an administrator
[reserves hosts for a workspace](admin-api.md#reserve-hosts-for-a-workspace), an `editor` can create a route that takes the
traffic of another one on the same gateways. Give a list of hosts to every workspace, or put the projects in
[clusters](deployment.md#separate-the-projects).

**Plugins are not isolated.**
LuaJIT does not isolate the memory of plugins from each other. A restricted environment prevents
accidents, not hostile code: a plugin loaded in the gateway must be trusted.

## Reporting a vulnerability

Please do not open a public issue. Use the
[private report of soaig-core](https://github.com/soaig-org/soaig-core/security/advisories/new) on GitHub.
