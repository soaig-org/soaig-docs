"""MkDocs hook: the counters of the site, read once at build time.

GitHub stars, forks and latest release of `extra.github_repo`, Docker Hub pulls of
`extra.docker_images` (added up). They are read here rather than in the browser, so that
visitors never call a third party. The Docs workflow rebuilds the site every day.

A value that cannot be read (image not published yet, no release, offline build) is None:
the templates then show no count, never a made-up one. Failures are logged at info level,
so that `mkdocs build --strict` still passes.

- Header: the `stats` variable of the templates (overrides/partials/source.html).
- Home page: the `<!-- project-stats -->` marker of the Markdown becomes the counter strip.
"""

import functools
import json
import logging
import os
import urllib.request

log = logging.getLogger("mkdocs.hooks.project_stats")

_MARKER = "<!-- project-stats -->"

_LABELS = {
    "en": {
        "strip": "The project in figures",
        "stars": "GitHub stars",
        "pulls": "Docker pulls",
        "release": "latest release",
        "license": "license",
        "soon": "Soon",
    },
    "fr": {
        "strip": "Le projet en chiffres",
        "stars": "étoiles GitHub",
        "pulls": "pulls Docker",
        "release": "dernière version",
        "license": "licence",
        "soon": "Bientôt",
    },
}


def short(count):
    """Formats a count the way Material shows the GitHub stars: 950, 3.8k, 1.2M."""
    if count is None:
        return None
    for limit, suffix in ((1_000_000, "M"), (1_000, "k")):
        if count >= limit:
            # Rounded down: 999,999 is 999.9k, not 1000k
            return f"{count * 10 // limit / 10:.1f}".removesuffix(".0") + suffix
    return str(count)


def _get(url, headers=None):
    try:
        request = urllib.request.Request(url, headers=headers or {})
        with urllib.request.urlopen(request, timeout=10) as response:
            data = json.load(response)
    except (OSError, ValueError) as error:
        log.info("Counter unavailable, %s: %s", url, error)
        return {}
    return data if isinstance(data, dict) else {}


def _github(path):
    headers = {"Accept": "application/vnd.github+json"}
    # Set by the Docs workflow: raises the rate limit of the GitHub API
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    return _get(f"https://api.github.com/repos/{path}", headers)


@functools.cache
def _stats(repo, images):
    """One read per build, shared by every language."""
    repository = _github(repo)
    pulls = [_get(f"https://hub.docker.com/v2/repositories/{image}/").get("pull_count") for image in images]
    pulls = [count for count in pulls if isinstance(count, int)]
    return {
        "stars": short(repository.get("stargazers_count")),
        "forks": short(repository.get("forks_count")),
        "release": _github(f"{repo}/releases/latest").get("tag_name"),
        "pulls": short(sum(pulls)) if pulls else None,
    }


def _read(config):
    return _stats(config.extra["github_repo"], tuple(config.extra["docker_images"]))


def _strip(config, language):
    stats, text = _read(config), _LABELS[language]
    repo = f"https://github.com/{config.extra['github_repo']}"
    docker = f"https://hub.docker.com/r/{config.extra['docker_images'][0]}"
    tiles = [
        # Unlike an image or a release, the repository exists: no count means a failed read
        (":fontawesome-brands-github:", stats["stars"] or "-", text["stars"], repo),
        # No link to an image that is not published yet
        (":fontawesome-brands-docker:", stats["pulls"], text["pulls"], docker if stats["pulls"] else None),
        (":material-tag-outline:", stats["release"], text["release"], f"{repo}/releases" if stats["release"] else None),
        (":material-scale-balance:", "Apache 2.0", text["license"], f"{repo}/blob/main/LICENSE"),
    ]
    items = []
    for icon, value, label, link in tiles:
        state = "" if value else " soaig-stat--soon"
        body = (
            f'<span class="soaig-stat__value">{icon} {value or text["soon"]}</span>'
            f'<span class="soaig-stat__label">{label}</span>'
        )
        tag = (
            f'<a class="soaig-stat{state}" href="{link}">{body}</a>'
            if link
            else f'<span class="soaig-stat{state}">{body}</span>'
        )
        items.append(tag)
    return (
        f'<div class="soaig-stats" role="group" aria-label="{text["strip"]}" markdown="span">'
        + "".join(items)
        + "</div>"
    )


def on_page_markdown(markdown, page, config, **kwargs):
    if _MARKER in markdown:
        markdown = markdown.replace(_MARKER, _strip(config, config.theme["language"]))
    return markdown


def on_page_context(context, page, config, nav, **kwargs):
    context["stats"] = _read(config)
    return context
