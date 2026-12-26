"""MkDocs hook: a copy of each page in Markdown, next to its index.html, for AI assistants.

The copy is written from the finished page and not from its source: the settings of the plugins,
the diagrams and the counters are there, as text. A diagram becomes the text that describes it.
It comes after the hooks that fill the pages. hooks/llms.py puts the English copies in one file.
"""

import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

_VOID = {"br", "hr", "img", "input", "stop"}
_SKIPPED = {"form", "input", "script", "style", "svg"}
# The sign next to a title, the colors of a chart, and the screenshot that repeats the light one
_SKIPPED_CLASSES = {"headerlink", "soaig-chart__legend", "soaig-shot__dark"}
_CONTAINERS = {"address", "article", "div", "figure", "noscript", "section"}
_BLOCKS = _CONTAINERS | {"blockquote", "details", "dl", "figcaption", "ol", "p", "pre", "summary", "svg", "table", "ul"}
_BLOCKS |= {"h1", "h2", "h3", "h4", "h5", "h6", "hr"}


class _Element:
    def __init__(self, tag, attributes=()):
        self.tag, self.attributes, self.children = tag, dict(attributes), []

    @property
    def classes(self):
        return (self.attributes.get("class") or "").split()

    @property
    def description(self):
        """The text of a drawing, for those who do not see it."""
        return self.attributes.get("aria-label") if self.attributes.get("role") == "img" else None

    @property
    def is_skipped(self):
        return (
            (self.tag in _SKIPPED and not self.description)
            or "hidden" in self.attributes
            or self.attributes.get("aria-hidden") == "true"
            or not _SKIPPED_CLASSES.isdisjoint(self.classes)
        )

    def elements(self, *tags):
        for child in self.children:
            if isinstance(child, _Element):
                if child.tag in tags:
                    yield child
                else:
                    yield from child.elements(*tags)

    def text(self):
        return "".join(child if isinstance(child, str) else child.text() for child in self.children)


class _Tree(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.root = _Element("div")
        self._open = [self.root]
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attributes):
        element = _Element(tag, attributes)
        self._open[-1].children.append(element)
        if tag not in _VOID:
            self._open.append(element)

    def handle_startendtag(self, tag, attributes):
        self._open[-1].children.append(_Element(tag, attributes))

    def handle_endtag(self, tag):
        if tag not in _VOID:
            if self._open[-1].tag != tag:
                raise ValueError(f"</{tag}> closes <{self._open[-1].tag}>")
            self._open.pop()

    def handle_data(self, data):
        self._open[-1].children.append(data)


class _Writer:
    """Writes the elements of a page whose address is `url`."""

    def __init__(self, url):
        self._url = url

    def inline(self, children):
        parts, previous = [], None
        for child in children:
            if isinstance(child, str):
                parts.append(child)
            elif not child.is_skipped:
                # Only the style of the site separates two elements that touch each other
                if isinstance(previous, _Element):
                    parts.append(" ")
                parts.append(self._inline_element(child))
            else:
                continue
            previous = child
        return " ".join("".join(parts).split())

    def _inline_element(self, element):
        if element.description:
            return element.description
        if element.tag == "code":
            return f"`{element.text()}`"
        if element.tag == "br":
            return " "
        if element.tag == "img":
            return f"![{element.attributes['alt']}]({self._address(element.attributes['src'])})"
        text = self.inline(element.children)
        if not text:
            return ""
        if element.tag == "strong":
            return f"**{text}**"
        if element.tag == "em":
            return f"*{text}*"
        # An image that links to itself is only an image
        if element.tag == "a" and not text.startswith("!["):
            return f"[{text}]({self._address(element.attributes['href'])})"
        return text

    def _address(self, address):
        return urljoin(self._url, address)

    def blocks(self, children):
        """The blocks of an element; the text between them makes paragraphs."""
        blocks, line = [], []
        for child in [*children, _Element("p")]:
            if isinstance(child, str) or child.tag not in _BLOCKS:
                line.append(child)
                continue
            if child.is_skipped:
                continue
            blocks += [self.inline(line), self._block(child)]
            line = []
        return "\n\n".join(filter(None, blocks))

    def _block(self, element):
        if element.description:
            return f"*{element.description}*"
        if "admonition" in element.classes:
            return re.sub(r"^", "> ", self.blocks(element.children), flags=re.M).replace("> \n", ">\n")
        if "highlight" in element.classes:
            return self._code(element)
        if element.tag in _CONTAINERS or element.tag == "details":
            return self.blocks(element.children)
        if element.tag == "table":
            return self._table(element)
        if element.tag in ("ul", "ol"):
            return self._list(element)
        if element.tag == "dl":
            return self._definitions(element)
        text = self.inline(element.children)
        if element.tag[0] == "h" and text:
            return f"{'#' * int(element.tag[1])} {text}"
        if text and (element.tag == "summary" or "admonition-title" in element.classes):
            return f"**{text}**"
        return text

    def _code(self, element):
        language = next(
            (name.removeprefix("language-") for name in element.classes if name.startswith("language-")), ""
        )
        code = next(element.elements("pre")).text().strip("\n")
        return f"```{language.replace('text', '')}\n{code}\n```"

    def _table(self, element):
        rows = [
            [self.inline(cell.children).replace("|", "\\|") for cell in row.elements("th", "td")]
            for row in element.elements("tr")
        ]
        rows.insert(1, ["---"] * len(rows[0]))
        return "\n".join(f"| {' | '.join(row)} |" for row in rows)

    def _list(self, element):
        items = []
        for number, item in enumerate(element.elements("li"), start=1):
            mark = f"{number}. " if element.tag == "ol" else "- "
            items.append(mark + self.blocks(item.children).replace("\n", "\n" + " " * len(mark)))
        return re.sub(r"[ ]+$", "", "\n".join(items), flags=re.M)

    def _definitions(self, element):
        lines = []
        for part in element.elements("dt", "dd"):
            text = self.inline(part.children)
            lines.append(f"- {text}:" if part.tag == "dt" else f"  - {text}")
        return "\n".join(lines)


def convert(html, url):
    return _Writer(url).blocks(_Tree(html).root.children)


def on_page_content(content, page, **kwargs):
    facts = {"title": page.meta["title"], "description": page.meta["description"], "url": page.canonical_url}
    # A text in JSON is also one in YAML
    head = "\n".join(f"{name}: {json.dumps(value, ensure_ascii=False)}" for name, value in facts.items())
    page.meta["copy"] = f"---\n{head}\n---\n\n{convert(content, page.canonical_url)}\n"
    return content


def on_post_page(output, page, **kwargs):
    path = Path(page.file.abs_dest_path).with_suffix(".md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page.meta["copy"], encoding="utf-8")
    return output
