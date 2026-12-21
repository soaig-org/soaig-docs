# soaig-docs

Source of [soaig.org](https://soaig.org), the website and documentation of Soaig, "So AI Gateway": a minimalist,
open source API gateway that becomes an AI gateway. Built with Material for MkDocs, in English and in French, and
published on GitHub Pages at each push to `main`.

## Structure

| Path | Content |
| --- | --- |
| `docs/` | Pages: `page.md` in English, `page.fr.md` in French. Images in `assets/`, one stylesheet per part of the site in `stylesheets/` |
| `diagrams/` | Diagrams, put in a page by `<!-- diagram: name -->`. One file holds the text of every language: `{{English\|Français}}` |
| `hooks/` | MkDocs hooks in Python: diagrams, tables, counters, metadata for the search engines |
| `overrides/` | Templates that extend the theme |
| `tests/` | Tests of the hooks and of the built site |
| `tools/` | Checks run by the Git hooks and by CI |
| `mkdocs.yml` | Navigation, languages, hooks |

## Commands

```bash
uv run mkdocs serve                           # preview
uv run lefthook install                       # Git hooks, once
uv run lefthook run pre-commit --all-files    # format and lint
tools/check.sh                                # translations, strict build, tests
```

Both checks must pass before a pull request. CI runs the same ones.

## Rules

### Commits and pull requests

- [Conventional Commits](https://www.conventionalcommits.org/), checked by a Git hook: `type: subject`, 72 characters
  at most, in the imperative mood. Types: `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `build`, `ci`, `chore`.
- `main` only changes through a pull request with a green CI. One subject per pull request.
- Never bypass a hook (`--no-verify`), and never skip a test to make a check pass.

### Content

- Change the English and the French page together. The commands and samples are identical in both.
- Only write what is true. "Available" means that the feature works in the released version of
  [soaig-core](https://github.com/soaig-org/soaig-core). Anything else is "Planned", the AI features included.
- No figure that was not measured, and no date that was not announced.
- Check commands and YAML samples against soaig-core before you write them (`soaigctl validate`).
- Write short sentences and plain words. Say what the reader can do.
- Each page has its own `title` (60 characters at most with the name of the site) and `description` (60 to 160).

### Design and code

- The logo has a single color: navy on a light background, white on a dark one.
- Orange `#FF9F45` is the only accent. Colors come from the variables of `docs/stylesheets/theme.css`, for the light and
  the dark scheme.
- Look at a visual change in both schemes, on a desktop and on a phone (390 pixels wide).
- No call to a third party from the browser: fonts and counters are read while the site is built.
- No JavaScript when CSS is enough. Animations stop with `prefers-reduced-motion`.
- A new hook comes with its tests in `tests/test_hooks.py`.
- Keep the site minimalist: no dependency or page without a clear need.

## When a version of soaig-core is released

Update, in both languages: the tag in `getting-started`, the version in `features`, the state in `roadmap` and in
`diagrams/roadmap.html`, then the pages of the features that changed.
