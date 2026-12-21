<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/soaig-org/.github/main/assets/soaig-logo-dark.svg">
    <img src="https://raw.githubusercontent.com/soaig-org/.github/main/assets/soaig-logo.svg" width="120" alt="Soaig">
  </picture>
</p>

<h1 align="center">soaig-docs</h1>

<p align="center">Source of <a href="https://soaig.org">soaig.org</a>, the website and documentation of Soaig.<br>Questions and ideas are welcome on <a href="https://discord.gg/WNWESv4jex">Discord</a>.</p>

Built with [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) and published on GitHub
Pages by the [Docs workflow](.github/workflows/docs.yml), on each push to `main` and once a day.

## Preview

```bash
python3 -m venv .venv
.venv/bin/pip install -r docs/requirements.txt
.venv/bin/mkdocs serve
```

Before a pull request, run what the workflow runs:

```bash
tools/check-translations.sh
.venv/bin/mkdocs build --strict
```

## Translations

English is at the root of the site and French under `/fr/`. Each page has one file per language:
`docs/page.md` in English, `docs/page.fr.md` in French. Change both in the same pull request.

To add a language, for example Spanish:

1. Add the `es` locale to the `i18n` plugin in `mkdocs.yml`, with the titles of the navigation.
2. Add its labels to `overrides/hooks/project_stats.py`, its texts to `overrides/diagrams/` and its code to
   `_LANGUAGES` in `overrides/hooks/diagrams.py`, and its Open Graph locale and home page address
   to `overrides/main.html`.
3. Create the `docs/*.es.md` files. A missing page is shown in English.
4. Add `es` to `locales` in `tools/check-translations.sh` once every page is translated.

## Diagrams

`<!-- diagram: name -->` in a page shows `overrides/diagrams/name.svg` (or `.html`). One file serves every
language: `{{Your API|Votre API}}` holds the English and the French text. The colors come from the classes at the
end of `docs/stylesheets/extra.css`, for the light and the dark scheme.

## Counters

The GitHub stars, Docker Hub pulls and latest release are read while the site is built, by
`overrides/hooks/project_stats.py`. The browser of a visitor never calls GitHub or Docker Hub. A Docker or release counter
without data shows "Soon" on the home page and is left out of the header.

## License

[Apache 2.0](LICENSE)
