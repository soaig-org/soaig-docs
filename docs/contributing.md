---
title: "Contribute to an open source API gateway"
description: "Contribute to Soaig: repositories, ideas, code, documentation and translations."
---

# Contributing

Soaig is starting, and an opinion today weighs more than a patch in a year.

## The repositories

| Repository | Content |
| --- | --- |
| [soaig-core](https://github.com/soaig-org/soaig-core) | Gateway, control plane, command line, essential plugins |
| [soaig-marketplace](https://github.com/soaig-org/soaig-marketplace) | The other official plugins, and the catalog |
| [soaig-portal](https://github.com/soaig-org/soaig-portal) | Admin portal |
| [soaig-charts](https://github.com/soaig-org/soaig-charts) | Helm chart |
| [soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template) | Starting point of a plugin |
| [soaig-docs](https://github.com/soaig-org/soaig-docs) | This site |
| [soaig-demo](https://github.com/soaig-org/soaig-demo) | Public demonstration, [demo.soaig.org](https://demo.soaig.org) |
| [soaig-bench](https://github.com/soaig-org/soaig-bench) | Performance tests, and comparison with other gateways |

## Your first contribution

1. Pick a subject: a page to clarify, a bug, or an idea to discuss in an
   [issue](https://github.com/soaig-org/soaig-core/issues) before you write code.
2. Fork the repository and follow its README. For the code, `./start.sh` in soaig-core starts everything
   with Docker and reloads your changes. `./start.sh test` runs the tests.
3. Open a pull request on one subject, that says why the change is needed. Sign off your commits with
   `git commit -s`.

The [contribution guide](https://github.com/soaig-org/.github/blob/main/CONTRIBUTING.md) has the details, and the
[decision records](https://github.com/soaig-org/soaig-core/blob/main/docs/adr/README.md) explain the choices of
architecture.

## How to help

- **Join the conversation**: questions, ideas and progress are on [Discord](https://discord.gg/WNWESv4jex).
- **Tell us about your use case**: which APIs, which agents, which constraints. Open an
  [issue](https://github.com/soaig-org/soaig-core/issues).
- **Write code**: tests are part of each change, and the [coverage](quality.md#a-high-test-coverage) has a minimum.
- **Improve this site**: the pencil at the top of each page opens it on GitHub.
- **Translate**: each page is a Markdown file per language. The
  [README of soaig-docs](https://github.com/soaig-org/soaig-docs#translations) explains how to add one.
- **Add a star** to [soaig-core](https://github.com/soaig-org/soaig-core): it helps others find the project.
