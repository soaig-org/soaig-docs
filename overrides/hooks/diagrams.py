"""MkDocs hook: puts the diagrams of overrides/diagrams/ in the pages.

`<!-- diagram: name -->` becomes the content of name.svg or name.html. The diagrams are inlined
rather than linked, so that they follow the font and the color scheme of the site.

One file serves every language: `{{Clients|Clients}}` holds the text of each one, in the order of
_LANGUAGES. `{{logo}}` is the drawing of docs/assets/soaig-logo.svg, 256 units wide, in the
current text color.
"""

import functools
import pathlib
import re

_LANGUAGES = ("en", "fr")
_ROOT = pathlib.Path(__file__).resolve().parents[2]
_MARKER = re.compile(r"<!-- diagram: ([\w-]+) -->")
_TEXT = re.compile(r"\{\{([^{}]*)\}\}")


@functools.lru_cache(maxsize=None)
def _logo():
    svg = (_ROOT / "docs/assets/soaig-logo.svg").read_text(encoding="utf-8")
    svg = re.sub(r"<metadata>.*?</metadata>|</?svg[^>]*>", "", svg, flags=re.S)
    return svg.replace("#1B1F3B", "currentColor")


def _render(name, language):
    source = next((_ROOT / "overrides/diagrams").glob(f"{name}.*"), None)
    if source is None:
        raise ValueError(f"No diagram named {name} in overrides/diagrams")

    def text(match):
        if match[1] == "logo":
            return _logo()
        texts = match[1].split("|")
        if len(texts) != len(_LANGUAGES):
            raise ValueError(f"{source.name}: one text per language expected in {match[0]}")
        return texts[_LANGUAGES.index(language)]

    return _TEXT.sub(text, source.read_text(encoding="utf-8"))


def on_page_content(html, page, config, **kwargs):
    return _MARKER.sub(lambda match: _render(match[1], config.theme["language"]), html)


def on_serve(server, config, builder, **kwargs):
    server.watch(str(_ROOT / "overrides/diagrams"))
    return server
