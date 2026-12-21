---
title: "API gateway security: mTLS, signed images"
description: "Security of Soaig: separated planes, mTLS, hashed tokens, signed images, and how to report a vulnerability."
---

# Security

!!! note "Design goals"
    The measures below are acceptance criteria of v1.0. Vaults and the audit log are not built yet, and
    nothing has been audited by a third party.

## By design

- **Separated planes**: the gateways exposed to the internet never serve the Admin API.
- **Gateways call, they are not called**: each one opens its connection to the control plane, over mTLS
  with its own certificate. No administration port is opened on it.
- **Signed configuration**: a gateway refuses a snapshot whose signature is not valid.
- **Tokens shown once**: only the hash of an API token is stored. Its `soaig_` prefix lets secret
  scanners spot it in a repository.
- **Secrets by reference**: configurations point to a vault instead of holding secrets, which are masked in
  the logs.
- **Audit log**: each change of configuration is recorded with its author.

## Delivery

Images will be signed with cosign and published with their SBOM and provenance. Dependencies are pinned
and updated by Dependabot. Containers run without root privileges, on a read-only file system.

## Known limit

LuaJIT does not isolate the memory of plugins from each other. A restricted environment prevents
accidents, not hostile code: a plugin loaded in the gateway must be trusted.

## Reporting a vulnerability

Please do not open a public issue. Use the
[private report of soaig-core](https://github.com/soaig-org/soaig-core/security/advisories/new) on GitHub.
