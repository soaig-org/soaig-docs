"""MkDocs hook: writes /llms.txt, the summary of the site for AI assistants (llmstxt.org).

It lists the English pages in the order of the menu, with their descriptions and the address of
their copy in Markdown (hooks/markdown_copies.py); the French pages have the same addresses
under /fr/. /llms-full.txt holds all these copies.
"""

from pathlib import Path

_SUMMARY = (
    "Soaig (So AI Gateway) is the minimalist API Gateway + APP Gateway + AI Gateway + WAF, open source, that you host"
    " yourself: an API gateway, MCP Apps, an AI gateway for LLM providers and MCP, and a web application firewall."
)
_FACTS = [
    "- Status: the versions before 1.0 are there to try it, not for production.",
    "- It runs on OpenResty (NGINX and Lua), from one container and one YAML file. The control plane, in Go with"
    " PostgreSQL, is optional, and the gateways keep serving when it stops.",
    "- Everything beyond the core is a plugin, off until you turn it on: authentication, quotas, cache, WAF with the"
    " OWASP rules, token budgets, MCP tools made from a REST API.",
]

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
        f"> {_SUMMARY}",
        "",
        *_FACTS,
        f"- Source code: {config.repo_url}, under the Apache 2.0 license, with no paid edition.",
        "- The links below lead to the pages in Markdown. Without `index.md`, the address is the one of the web page.",
        f"- The whole documentation in one file: {config.site_url}llms-full.txt",
        f"- Every page also exists in French under {config.site_url}fr/.",
    ]
    section = None
    for page in _english["pages"]:
        if page.is_homepage:
            continue
        if page.ancestors[-1].title != section:
            section = page.ancestors[-1].title
            lines += ["", f"## {section}", ""]
        lines.append(f"- [{page.title}]({page.canonical_url}index.md): {page.meta['description']}")
    Path(config.site_dir, "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    copies = "\n".join(page.meta["copy"] for page in _english["pages"])
    Path(config.site_dir, "llms-full.txt").write_text(copies, encoding="utf-8")
