#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["pyyaml==6.0.3"]
# ///
"""Writes data/plugins.json: what hooks/plugins.py shows of each official plugin.

The manifests and the JSON Schemas come from the release VERSION of soaig-core, for the plugins of the
image, and from soaig-marketplace for the others, with the logos. The French texts come from the commit of
soaig-portal that this release serves.

Usage: tools/plugins.py [revision of soaig-core [of soaig-marketplace [of soaig-portal]]]
Give revisions, such as main, to prepare the pages of a version that is not released yet.
"""

import ast
import json
import re
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path
from xml.etree import ElementTree

import yaml

VERSION = "0.12.0"
OUTPUT = Path(__file__).parents[1] / "data/plugins.json"
SVG = "{http://www.w3.org/2000/svg}"
LIMITS = ("minimum", "exclusiveMinimum", "maximum", "maxItems")
# Written as code in the descriptions: addresses, fields such as ARGS:comment, names with a _
TECHNICAL = re.compile(
    r"https?://[^\s,]*[^\s,.:]|\b[A-Z]+:[\w.*-]*\w|\b\w+_\w+(?::[\w-]+)?|\(\?i\)|\{0,999\}|(?:/shop)?/orders[\w/{}]*|\*"
)
# Between quotes in the descriptions, and not a value of their setting
QUOTED = ("block", "soaigctl tools")

# Settings that have no description in the JSON Schemas of soaig-core
MISSING = {
    "correlation-id header_name": ("Header that carries the identifier.", "En-tête qui porte l'identifiant."),
    "cors methods": ("Allowed methods.", "Méthodes autorisées."),
    "mcp tools[].method": ("Method of the operation.", "Méthode de l'opération."),
    "mock status": ("Status of the response.", "Statut de la réponse."),
    "rate-limiting limits[].window": ("Length of the sliding window.", "Durée de la fenêtre glissante."),
    "rate-limiting limits[].limit": ("Requests allowed in the window.", "Requêtes autorisées dans la fenêtre."),
    "request-transformer query": ("Parameters of the URL.", "Paramètres de l'URL."),
    "token-budget budgets[].tokens": ("Tokens allowed in the window.", "Tokens autorisés dans la fenêtre."),
    "token-budget weights.input": ("Input that no cache holds.", "Entrée absente du cache."),
    "token-budget weights.output": ("Output of the model.", "Sortie du modèle."),
}


def download(repository, revision, folder):
    """Extracts a revision of a repository, and returns its root."""
    address = f"https://codeload.github.com/soaig-org/{repository}/tar.gz/{revision}"
    with (
        urllib.request.urlopen(address, timeout=60) as response,
        tarfile.open(fileobj=response, mode="r|gz") as archive,
    ):
        archive.extractall(folder / repository, filter="data")
    return next((folder / repository).iterdir())


def served_portal(core):
    dockerfile = (core / "docker/control-plane.Dockerfile").read_text(encoding="utf-8")
    return re.search(r"soaig-portal\.git#([0-9a-f]{40})", dockerfile)[1]


def read_french(portal):
    source = (portal / "src/i18n/fr.schemas.ts").read_text(encoding="utf-8")
    text = r"""(?:"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')"""
    # The site writes straight apostrophes
    return {
        ast.literal_eval(en): ast.literal_eval(fr).replace("\N{RIGHT SINGLE QUOTATION MARK}", "'")
        for en, fr in re.findall(rf"({text}):\s*({text})", source)
    }


def to_path(shape):
    """Path of a shape of a logo. A circle is two halves."""
    if shape.tag != f"{SVG}circle":
        return shape.attrib["d"]
    x, y, r = (float(shape.attrib[name]) for name in ("cx", "cy", "r"))
    return f"M{x - r:g} {y:g}a{r:g} {r:g} 0 1 0 {2 * r:g} 0a{r:g} {r:g} 0 1 0 {-2 * r:g} 0z"


def read_logo(folder):
    """Paths of a logo, that the site draws with its own light: the tinted shape, then the lines."""
    logo = {}
    for shape in ElementTree.parse(folder / "logo.svg").iter():
        if shape.tag in (f"{SVG}path", f"{SVG}circle"):
            logo["line" if shape.attrib.get("fill") == "none" else "tint"] = to_path(shape)
    return logo


def to_markdown(text, values):
    """Writes as code the values of a setting, that the schemas put between quotes, and the technical words."""
    for value in values:
        text = re.sub(rf'"{re.escape(str(value))}"|«\s{re.escape(str(value))}\s»', f"`{value}`", text)
    parts = re.split(r"(`[^`]*`)", text)
    return "".join(part if part.startswith("`") else mark_words(part) for part in parts)


def mark_words(text):
    return TECHNICAL.sub(r"`\g<0>`", text)


def describe(plugin, name, schema, french):
    english = schema.get("description")
    texts = MISSING[f"{plugin} {name}"] if english is None else (english, french[english])
    values = [*QUOTED, *schema.get("enum", []), *re.findall(r"`([^`]+)`", texts[0])]
    return dict(zip(("en", "fr"), (to_markdown(text, values) for text in texts), strict=True))


def type_of(values):
    """Type of a setting whose schema only lists its values."""
    return "integer" if values and all(isinstance(value, int) for value in values) else "string"


def flatten(plugin, schema, french, prefix=""):
    """Lists the settings of an object, each one followed by the ones that it holds."""
    settings = []
    for key, value in schema.get("properties", {}).items():
        if "const" in value:
            continue
        name, items = prefix + key, value.get("items", {})
        setting = {"name": name, "required": key in schema.get("required", [])}
        setting["type"] = value.get("type") or type_of(value.get("enum", []))
        if setting["type"] == "object" and "additionalProperties" in value and "properties" not in value:
            setting["type"] = "map"
        if values := value.get("enum") or items.get("enum"):
            setting["values"] = values
        setting |= {limit: value[limit] for limit in LIMITS if limit in value}
        if value.get("default") not in (None, [], {}) and not isinstance(value["default"], dict):
            setting["default"] = value["default"]
        setting["description"] = describe(plugin, name, value, french)
        settings.append(setting)
        if value.get("additionalProperties") is True:  # a document of someone else, such as OpenAPI
            continue
        settings += flatten(plugin, value, french, f"{name}.")
        settings += flatten(plugin, items, french, f"{name}[].")
    return settings


def read_plugins(repository, bundled, french):
    folders = [path.parent for path in repository.glob("plugins/*/plugin.yaml")]
    return {path.name: read_plugin(path, french) | {"bundled": bundled} for path in folders}


def read_plugin(folder, french):
    manifest = yaml.safe_load((folder / "plugin.yaml").read_text(encoding="utf-8"))
    schema = json.loads((folder / "schema.json").read_text(encoding="utf-8"))
    name, summary = manifest["name"], manifest["summary"]
    return {
        "category": manifest["category"],
        "priority": manifest["priority"],
        "scopes": manifest["scopes"],
        "protocols": manifest.get("protocols", ["http"]),
        "summary": {"en": summary, "fr": french[summary]},
        "logo": read_logo(folder),
        "settings": flatten(name, schema, french),
    }


def main(core_revision=f"refs/tags/v{VERSION}", marketplace_revision="main", portal_revision=None):
    with tempfile.TemporaryDirectory() as folder:
        core = download("soaig-core", core_revision, Path(folder))
        marketplace = download("soaig-marketplace", marketplace_revision, Path(folder))
        portal = download("soaig-portal", portal_revision or served_portal(core), Path(folder))
        french = read_french(portal)
        plugins = read_plugins(marketplace, False, french) | read_plugins(core, True, french)
    # In the order that the gateway runs them
    ordered = dict(sorted(plugins.items(), key=lambda item: (-item[1]["priority"], item[0])))
    content = json.dumps({"version": VERSION, "plugins": ordered}, ensure_ascii=False, indent=2)
    OUTPUT.write_text(content + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
