"""MkDocs hook: writes /llms.txt, the summary of the site for AI assistants (llmstxt.org).

It lists the English pages in the order of the menu, with their descriptions; the French
pages have the same addresses under /fr/.
"""

from pathlib import Path

_english = {}


def on_nav(nav, config, **kwargs):
    # The site is built once per language
    if config.theme["language"] == "en":
        _english["pages"] = nav.pages
    return nav


def on_post_build(config, **kwargs):
    lines = [
        f"# {config.site_name}",
        "",
        "> Soaig (So AI Gateway) is a minimalist, open source gateway for APIs. It is in development:"
        " the API gateway comes first, then MCP and LLM providers.",
        "",
        f"Source code: {config.repo_url} (Apache 2.0). Every page also exists in French under {config.site_url}fr/.",
    ]
    section = None
    for page in _english["pages"]:
        if page.is_homepage:
            continue
        if page.ancestors[-1].title != section:
            section = page.ancestors[-1].title
            lines += ["", f"## {section}", ""]
        lines.append(f"- [{page.title}]({page.canonical_url}): {page.meta['description']}")
    Path(config.site_dir, "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
