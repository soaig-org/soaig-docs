---
description: "Get started with Soaig: status of the images, deployment modes and development environment."
---

# Getting started

!!! warning "No image published yet"
    The Docker images below arrive with v0.1. Until then, follow
    [soaig-core](https://github.com/soaig-org/soaig-core): its README says what can already be run
    from the sources.

## Choose a mode

| Mode | What you run | Suited to |
| --- | --- | --- |
| Standalone | The gateway and one configuration file | A first try, a small setup, configuration driven by Git |
| Connected | Gateways, a control plane and PostgreSQL | Production, with or without the admin portal |

In standalone mode the gateway reads its file and needs nothing else. In connected mode it receives
its configuration from the control plane, and keeps serving if the control plane stops.

## The images

| Image | Content |
| --- | --- |
| `ltoinel/soaig-gateway` | The gateway and the official plugins |
| `ltoinel/soaig-control-plane` | The Admin API and the admin portal |

Both images will carry the same version number, for amd64 and arm64.

## Development environment

The sources will come with a `start.sh` script that starts the whole project in containers. Docker is
its only requirement: neither Go, Lua nor Node have to be installed.

## Next

- [Architecture](architecture.md): what each component does
- [Plugins](plugins.md): the policies you can apply
