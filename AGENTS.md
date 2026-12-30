# soaig-docs

Source of [soaig.org](https://soaig.org), the website and documentation of Soaig, "So AI Gateway": the minimalist,
open source API Gateway + APP Gateway + AI Gateway + WAF. Built with Material for MkDocs, in English and in French, and
published on GitHub Pages at each push to `main`.

## Structure

| Path | Content |
| --- | --- |
| `docs/` | Pages: `page.md` in English, `page.fr.md` in French. Images in `assets/`, one stylesheet per part of the site in `stylesheets/` |
| `diagrams/` | Diagrams, put in a page by `<!-- diagram: name -->`. One file holds the text of every language: `{{English\|Français}}` |
| `data/abaques.json` | Measurements of each performance test, read by the calculator of `docs/sizing.md` |
| `data/` | `plugins.json`, the official plugins: written by `tools/plugins.py`, never by hand |
| `hooks/` | MkDocs hooks in Python: diagrams, plugins, screenshots, tables, counters, metadata for the search engines, copies of the pages in Markdown for AI assistants |
| `overrides/` | Templates that extend the theme |
| `tests/` | Tests of the hooks and of the built site |
| `tools/` | Checks run by the Git hooks and by CI. `indexnow.py` tells Bing which pages changed. `screenshots/` takes the images of the portal manual |
| `mkdocs.yml` | Navigation, languages, hooks |

## Commands

```bash
uv run mkdocs serve                           # preview
uv run lefthook install                       # Git hooks, once
uv run lefthook run pre-commit --all-files    # format and lint
tools/check.sh                                # translations, strict build, tests
tools/abaques.py --help                       # add a performance test to data/abaques.json
tools/plugins.py                              # settings, texts and logos of the plugins, from soaig-core
tools/screenshots/capture.py                  # screenshots of docs/portal.md, needs Docker
```

Both checks must pass before a pull request. CI runs the same ones. Never skip a test to make them pass.

## Rules of this repository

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
- A new hook comes with its tests in `tests/test_hooks.py`: `tools/check.sh` fails under 95% of coverage.

## When a version of soaig-core is released

Update, in both languages: the `changelog`, the tags in `getting-started` and
in `docs/compose.yaml`, the version in `features`, the state in `roadmap` and in
`diagrams/roadmap.html`, the figures of `quality`, then the pages of the features that changed. For the plugins, set `VERSION` in
`tools/plugins.py`, run it, and give a new plugin its part in the page of its chapter, in `docs/plugins/`. For the portal, set `VERSION` in
`tools/screenshots/capture.py`, run it, and read `docs/portal.md` again next to the new images.
After the performance test, add its output to `data/abaques.json` with `tools/abaques.py`, and replace the numbers of `performance`:
the page only shows the last version measured.

A new variable of the containers goes in `settings`, a new field of a service or of a route in `configuration`, a new metric in
`integrations`.

## Rules of every Soaig repository

- **Commits** follow [Conventional Commits](https://www.conventionalcommits.org/): `type: subject` or `type(scope): subject`, 72 characters at most. Types: feat, fix, docs, test, refactor, perf, build, ci, chore. One subject for each commit.
- **Branches**: `main` only changes through a pull request whose checks pass. Never force push to it.
- **One issue for each branch**: open an issue in the repository first, or take an open one, then name the branch `type/issue-description`, with the types of the commits, in lowercase: `feat/123-short-description`. A name given by a tool, such as `claude/…`, is not one: create the right branch before the first push. The pull request says `Closes #123`. A change in several repositories has an issue and a branch in each.
- **Hooks**: run `lefthook install` once. Do not bypass them with `--no-verify`.
- **Clean code**: small functions with one purpose, names that explain, no dead code. A comment says why, not what.
- **Tests** come with the code, and a bug fix comes with a test that fails without it.
- **Original work**: never start from the code, the schemas or the documentation of a competing product. Start from the need, from a standard or from the documentation of the tools that we use. A table or an algorithm that comes from a standard names it in a comment.
- **Minimalism**: prefer less code, and add a dependency only when there is no reasonable way without it.
- **Security**: never commit a secret, not even for tests. Certificates and development tokens are generated on the machine, and [gitleaks](https://github.com/gitleaks/gitleaks) checks every commit. GitHub Actions are pinned by commit SHA, with the smallest permissions.
- **Documentation** is in simple English, changes with the code, and never announces what does not exist or a number that was not measured.
- **License**: Apache 2.0. Do not add code under an incompatible one.
