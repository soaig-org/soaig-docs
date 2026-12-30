<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/soaig-org/.github/main/assets/soaig-logo-dark.svg">
    <img src="https://raw.githubusercontent.com/soaig-org/.github/main/assets/soaig-logo.svg" width="120" alt="Soaig">
  </picture>
</p>

<h1 align="center">soaig-docs</h1>

<p align="center">
  <a href="https://soaig.org"><img src="https://img.shields.io/badge/product-Soaig-1B1F3B" alt="Product: Soaig"></a>
  <a href="https://github.com/soaig-org/soaig-docs/actions/workflows/docs.yml?query=branch%3Amain"><img src="https://github.com/soaig-org/soaig-docs/actions/workflows/docs.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="https://github.com/soaig-org/soaig-docs/actions/workflows/docs.yml?query=branch%3Amain"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fsoaig.org%2Fbadges%2Fcoverage.json" alt="Unit test coverage of the hooks"></a>
</p>

<p align="center">Source of <a href="https://soaig.org">soaig.org</a>, the website and documentation of Soaig, the minimalist API Gateway + APP Gateway + AI Gateway + WAF.<br>Questions and ideas are welcome on <a href="https://discord.gg/WNWESv4jex">Discord</a>.</p>

Built with [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) and published on GitHub
Pages by the [Docs workflow](.github/workflows/docs.yml), on each push to `main` and once a day.

## Preview

With [uv](https://docs.astral.sh/uv/), which installs Python and the versions of `uv.lock`:

```bash
uv run mkdocs serve
```

## Work on the site

```bash
uv run lefthook install
```

This installs the Git hooks: format, lint and search for secrets (with
[gitleaks](https://github.com/gitleaks/gitleaks), if you have it) before a commit, `tools/check.sh` before a push. It checks the
translations, builds the site in strict mode, then tests it. The unit tests must cover 95% of the hooks: the site publishes
the measure for the badge above. CI runs the same commands. Commit messages follow
[Conventional Commits](https://www.conventionalcommits.org/), such as `docs: explain the shared quotas`. Each branch
belongs to an issue and has its number: `docs/123-shared-quotas`.

| Folder | Content |
| --- | --- |
| `docs/` | Pages in Markdown, stylesheets and images |
| `data/` | Measurements of the performance tests, for the calculator |
| `diagrams/` | Diagrams of the pages |
| `data/` | The official plugins, written by `tools/plugins.py` from a release of soaig-core |
| `hooks/` | MkDocs hooks: diagrams, plugins, screenshots, tables, counters, metadata for the search engines, copies of the pages in Markdown for AI assistants |
| `overrides/` | Templates that extend the Material theme |
| `tests/` | Tests of the hooks and of the built site |
| `tools/` | Checks run by the Git hooks and by CI |

To contribute, read the [guide](https://github.com/soaig-org/.github/blob/main/CONTRIBUTING.md) shared by every
repository of Soaig.

## Translations

English is at the root of the site and French under `/fr/`. Each page has one file per language:
`docs/page.md` in English, `docs/page.fr.md` in French. Change both in the same pull request.

To add a language, for example Spanish:

1. Add the `es` locale to the `i18n` plugin in `mkdocs.yml`, with the titles of the navigation.
2. Add its labels to `hooks/project_stats.py`, its texts to `diagrams/` and its code to
   `_LANGUAGES` in `hooks/diagrams.py`, and its Open Graph locale and home page address
   to `overrides/main.html`.
3. Create the `docs/*.es.md` files. A missing page is shown in English.
4. Add `es` to `locales` in `tools/check-translations.sh` once every page is translated.

## Diagrams

`<!-- diagram: name -->` in a page shows `diagrams/name.svg` (or `.html`). One file serves every
language: `{{Your API|Votre API}}` holds the English and the French text. The colors come from the classes of
`docs/stylesheets/diagrams.css`, for the light and the dark scheme.

## Screenshots of the portal

`<!-- screenshot: name | text -->` shows an image of `docs/assets/portal/`, in the language and the color scheme of the
page. The text describes it. Nobody takes them by hand: `tools/screenshots/capture.py` starts the published images of
Soaig in Docker, fills them with an example, and takes all of them again. Give it names to take only some.

## Measurements of the calculator

`docs/sizing.md` estimates the gateways from `data/abaques.json`. The scripts of
[soaig-bench](https://github.com/soaig-org/soaig-bench), except `compare.sh`, print each result on a line that starts
with `MEASURE`. At the end of a performance test, add its output to the file:

```bash
tools/abaques.py --version 0.4.0 --commit 897628a --machine "Mac mini, Apple M5 Pro" --arch arm64 < result.txt
```

The build refuses a file that does not follow the format of `hooks/abaques.py`. The last measurement of each case counts, and only the
machine named in `reference_machine` gives the throughput. The tests run the calculator with Node.js.

## Counters

The GitHub stars, Docker Hub pulls and latest release are read while the site is built, by
`hooks/project_stats.py`. The browser of a visitor never calls GitHub or Docker Hub. A Docker or release counter
without data shows "Soon" on the home page and is left out of the header.

## License

[Apache 2.0](LICENSE)
