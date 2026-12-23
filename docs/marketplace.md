---
title: "API gateway plugin marketplace"
description: "The Soaig marketplace: a catalog of official and community plugins hosted on GitHub, and how to add yours. It opens with v1.0."
---

# Marketplace

!!! note "Planned: opens to the community with v1.0"
    The catalog waits for a stable plugin interface, so that an update of Soaig does not break the
    plugins of the community. Nothing on this page is available yet.

The marketplace is a Git repository with one list, `plugins.yaml`: the official plugins and those of the
community. The code of a plugin stays in the repository of its author, who keeps the ownership and the
maintenance.

## Add your plugin

1. **Write it**: create a public repository from
   [soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template), with tests and a license.
2. **Propose it**: open a pull request that adds a few lines to `plugins.yaml`.
3. **Checks**: the package is built from your commit, and its tests run.
4. **Review**: a maintainer reads the code of each version, not only of the first one.
5. **Publication**: the marketplace signs the package and adds it to the catalog.

```yaml
plugins:
  - name: hello
    repository: https://github.com/you/soaig-plugin-hello
    path: plugin
    license: Apache-2.0
    versions:
      - version: 0.1.0
        commit: "3f1c0de5b7a94e2286d0c1f8a97b3e5d4c6f7081"
```

The commit is exact. If you change your repository, nothing changes for the users until a new pull request.
The [guide of the marketplace](https://github.com/soaig-org/soaig-marketplace/blob/main/CONTRIBUTING.md) has each
step in detail, with what the review refuses.

## Install a plugin

- **Find**: the admin portal and the command line read the same catalog.
- **Install**: the control plane downloads the package, checks it and hands it to the gateways, which never
  contact GitHub. Each gateway checks the signature again.
- **Your own catalog**: a company can keep a private marketplace in the same format.

## Official or community

| Level | Review | Where the code lives | To install one |
| --- | --- | --- | --- |
| Official | Written and tested by the Soaig team | Repositories of `soaig-org` | Nothing to do |
| Community | Automated checks, then a maintainer reads each version | Repository of the author | The operator of the gateway accepts the plugins of the community |

!!! warning "Plugins of third parties"
    Soaig is not responsible for the code of a plugin of a third party, which sees all the traffic of the
    gateway. Install it only if you trust its author.

The review lowers the risk, it does not remove it. For sensitive data, prefer a cluster of gateways without any plugin
of a third party.
