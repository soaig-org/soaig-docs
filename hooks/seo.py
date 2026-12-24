"""MkDocs hook: dates of the pages, their place and questions of the FAQ, for the search engines.

- `date_published` and `date_modified`: first and last commit of the Markdown file, used by
  the structured data of overrides/main.html and by overrides/sitemap.xml. The Docs workflow
  checks out the whole history; a file not committed yet has no date.
- `breadcrumb`: name and address of the pages that lead to a page, itself included, for its
  `BreadcrumbList` structured data.
- `faq`: the `??? question` blocks of a page, for its `FAQPage` structured data.
"""

import functools
import html
import logging
import re
import subprocess

log = logging.getLogger("mkdocs.hooks.seo")

_QUESTION = re.compile(r'<details class="question"[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>', re.S)
_TAG = re.compile(r"<[^>]+>")


@functools.cache
def _git_dates(path):
    """(first, last) commit dates of a file, ISO 8601; None outside a git checkout."""
    try:
        out = subprocess.run(
            ["git", "log", "--follow", "--format=%cI", "--", path],
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        ).stdout.split()
    except (OSError, subprocess.SubprocessError) as error:
        log.info("No git dates for %s: %s", path, error)
        return None
    return (out[-1], out[0]) if out else None


def _text(fragment):
    return " ".join(html.unescape(_TAG.sub(" ", fragment)).split())


def on_page_markdown(markdown, page, **kwargs):
    if dates := _git_dates(page.file.abs_src_path):
        page.meta["date_published"], page.meta["date_modified"] = dates
    return markdown


def on_page_content(content, page, **kwargs):
    if faq := [{"question": _text(q), "answer": _text(a)} for q, a in _QUESTION.findall(content)]:
        page.meta["faq"] = faq
    return content


def on_page_context(context, page, config, nav, **kwargs):
    # plugins/access/ is under plugins/
    above = page.url.rstrip("/").rpartition("/")[0] + "/"
    parents = [other for other in nav.pages if other.url == above and other.parent]
    context["breadcrumb"] = [(step.title, step.canonical_url) for step in (*parents, page)]
    return context
