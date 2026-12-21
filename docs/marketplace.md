---
title: "API gateway plugin marketplace"
description: "The Soaig marketplace: a catalog of community plugins hosted on GitHub, opening with v1.0."
---

# Marketplace

!!! note "Opens with v1.0"
    The catalog waits for a stable plugin interface, so that an update of Soaig does not break the
    plugins of the community.

The marketplace is a Git repository with a catalog file, `marketplace.json`. Each entry points to the
repository of the author, who keeps the ownership and the maintenance of the plugin.

## How it will work

- **Publish**: create a repository from
  [soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template), tag a version, then open a
  pull request that adds the plugin to the catalog.
- **Find**: this page, the admin portal and the command line read the same catalog.
- **Install**: the plugin is pinned to an exact commit. The control plane downloads it, checks it and
  hands it to the gateways, which never contact GitHub.
- **Your own catalog**: a company can keep a private marketplace in the same format.

## Trust levels

| Level | Review | Where the code lives |
| --- | --- | --- |
| Official | Reviewed and tested by the Soaig team | `soaig-core`, delivered in the image |
| Verified | Security review at each major version | Repository of the author |
| Community | Automated checks only | Repository of the author, loaded after an explicit choice |
