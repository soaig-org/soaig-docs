"""MkDocs hook: the logo, the description and the settings of the official plugins.

They come from data/plugins.json, which tools/plugins.py writes from a release of soaig-core and from
soaig-marketplace: the pages always show every setting of this release.

- `<!-- plugins: security -->` lists the plugins of a chapter, with links to its page.
- `<!-- plugin: waf -->`, under the title of the plugin, tells what it does, where it applies and where
  to find it.
- `<!-- settings: waf -->` is the table of its settings.
- The title of a plugin gets its logo.
"""

import functools
import html
import json
import pathlib
import re

_DATA = pathlib.Path(__file__).resolve().parents[1] / "data/plugins.json"
_MARKER = re.compile(r"<!-- (plugins|plugin|settings): ([\w-]+) -->")
_TITLE = re.compile(r'(<h2 id="([\w-]+)">)(?=\2<)')

# The other categories of soaig-core have the name of their chapter
_CHAPTERS = {"authentication": "access", "authorization": "access", "AI": "ai"}

# A list longer than this one, such as the time zones, only shows its first values
_MOST_VALUES = 20
_FIRST_VALUES = 3

_TEXTS = {
    "en": {
        "columns": ("Setting", "Values", "Default", "Meaning"),
        "required": "required",
        "applies": "Applies to",
        "protocols": "Protocols",
        "bundled": "In the image of the gateway.",
        "marketplace": "To [install from the marketplace](../marketplace.md#install-a-plugin).",
        "scopes": {
            "global": "workspace",
            "paths": "its own paths",
            "service": "service",
            "route": "route",
            "consumer": "consumer",
        },
        "types": {
            "array": "list",
            "boolean": "`true` or `false`",
            "integer": "integer",
            "map": "names and values",
            "number": "number",
            "object": "group of settings",
            "string": "text",
        },
        "between": "{} to {}",
        "at_least": "{} or more",
        "above": "above {}, {} at most",
        "at_most": "{} at most",
        "others": "{} and {} others",
        "comma": ", ",
        "colon": ": ",
    },
    "fr": {
        "columns": ("Réglage", "Valeurs", "Défaut", "Sens"),
        "required": "obligatoire",
        "applies": "S'applique à",
        "protocols": "Protocoles",
        "bundled": "Dans l'image de la gateway.",
        "marketplace": "À [installer depuis la marketplace](../marketplace.md#installer-un-plugin).",
        "scopes": {
            "global": "workspace",
            "paths": "ses propres chemins",
            "service": "service",
            "route": "route",
            "consumer": "consumer",
        },
        "types": {
            "array": "liste",
            "boolean": "`true` ou `false`",
            "integer": "entier",
            "map": "noms et valeurs",
            "number": "nombre",
            "object": "groupe de réglages",
            "string": "texte",
        },
        "between": "{} à {}",
        "at_least": "{} ou plus",
        "above": "plus de {}, {} au plus",
        "at_most": "{} au plus",
        "others": "{} et {} autres",
        "comma": ", ",
        "colon": " : ",
    },
}


@functools.cache
def _plugins():
    return json.loads(_DATA.read_text(encoding="utf-8"))["plugins"]


def _find(name):
    if name not in _plugins():
        raise ValueError(f"No plugin named {name} in {_DATA.name}: write it with tools/plugins.py")
    return _plugins()[name]


def _chapter(plugin):
    return _CHAPTERS.get(plugin["category"], plugin["category"])


def _logo(name):
    """The drawing of the portal, with the light of the site."""
    logo = _find(name)["logo"]
    line = f'<path d="{logo["line"]}" fill="none"/>' if "line" in logo else ""
    return (
        '<svg class="soaig-plugin-logo" viewBox="0 0 24 24" aria-hidden="true">'
        f'<linearGradient id="logo-{name}" gradientUnits="userSpaceOnUse" x1="3" y1="3" x2="21" y2="21">'
        '<stop class="soaig-plugin-logo__start"/><stop class="soaig-plugin-logo__middle" offset="0.5"/>'
        '<stop class="soaig-plugin-logo__end" offset="1"/></linearGradient>'
        f'<g stroke="url(#logo-{name})"><path d="{logo["tint"]}" fill="url(#logo-{name})" fill-opacity="0.28"/>'
        f"{line}</g></svg>"
    )


def _catalog(chapter, language):
    cards = [
        # The address /plugins/#waf was the one of the plugin before each chapter had its page
        f'<li id="{name}"><a href="{chapter}/#{name}">{_logo(name)}<strong>{name}</strong>'
        f"<span>{html.escape(plugin['summary'][language], quote=False)}</span></a></li>"
        for name, plugin in _plugins().items()
        if _chapter(plugin) == chapter
    ]
    if not cards:
        raise ValueError(f"No plugin in the chapter {chapter}")
    return f'<ul class="soaig-plugins">{"".join(cards)}</ul>'


def _summary(name, language):
    plugin, texts = _find(name), _TEXTS[language]
    scopes = ", ".join(texts["scopes"][scope] for scope in plugin["scopes"])
    protocols = ", ".join({"http": "HTTP", "grpc": "gRPC"}[protocol] for protocol in plugin["protocols"])
    return (
        f"{plugin['summary'][language]}\n\n"
        f"{texts['applies']}{texts['colon']}{scopes}. {texts['protocols']}{texts['colon']}{protocols}. "
        f"{texts['bundled' if plugin['bundled'] else 'marketplace']}\n"
        "{ .soaig-plugin-facts }"
    )


def _codes(values, texts):
    return texts["comma"].join(f"`{json.dumps(v) if isinstance(v, bool) else v}`" for v in values)


def _choices(values, texts):
    if len(values) <= _MOST_VALUES:
        return _codes(values, texts)
    return texts["others"].format(_codes(values[:_FIRST_VALUES], texts), len(values) - _FIRST_VALUES)


def _values(setting, texts):
    low, high, above = (setting.get(limit) for limit in ("minimum", "maximum", "exclusiveMinimum"))
    kind = texts["types"][setting["type"]]
    if "values" in setting:
        codes = _choices(setting["values"], texts)
        return f"{kind}{texts['colon']}{codes}" if setting["type"] == "array" else codes
    if "maxItems" in setting:
        limit = texts["at_most"].format(setting["maxItems"])
    elif above is not None:
        limit = texts["above"].format(above, high)
    elif high is not None:
        limit = texts["between"].format(low, high)
    elif low is not None:
        limit = texts["at_least"].format(low)
    else:
        return kind
    return f"{kind}{texts['comma']}{limit}"


def _default(setting, texts):
    if setting["required"]:
        return texts["required"]
    if "default" not in setting:
        return ""
    default = setting["default"]
    return _codes(default if isinstance(default, list) else [default], texts)


def _settings(name, language):
    texts = _TEXTS[language]
    rows = [texts["columns"], ("---",) * 4]
    for setting in _find(name)["settings"]:
        meaning = setting["description"][language].removesuffix(".")
        rows.append((f"`{setting['name']}`", _values(setting, texts), _default(setting, texts), meaning))
    return "\n".join(f"| {' | '.join(row)} |" for row in rows)


_BLOCKS = {"plugins": _catalog, "plugin": _summary, "settings": _settings}


def on_page_markdown(markdown, page, config, **kwargs):
    return _MARKER.sub(lambda match: _BLOCKS[match[1]](match[2], config.theme["language"]), markdown)


def on_page_content(content, page, config, **kwargs):
    def title(match):
        return match[1] + _logo(match[2]) if match[2] in _plugins() else match[0]

    return _TITLE.sub(title, content)


def on_serve(server, config, builder, **kwargs):
    server.watch(str(_DATA))
    return server
