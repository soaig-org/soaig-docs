"""MkDocs hook: puts the screenshots of the portal in the pages.

`<!-- screenshot: name | text -->` becomes the image docs/assets/portal/<language>/<name>, in the
color scheme of the site, with a link to its full size. The text describes it to those who do not
see it. tools/screenshots/capture.py takes the images.
"""

import html
import pathlib
import re

from mkdocs.utils import get_relative_url

_DOCS = pathlib.Path(__file__).resolve().parents[1] / "docs"
_MARKER = re.compile(r"<!-- screenshot: ([\w-]+) \| (.+?) -->", re.S)


def _image(name, scheme, text, page, language):
    path = f"assets/portal/{language}/{name}-{scheme}.webp"
    if not (_DOCS / path).is_file():
        raise ValueError(f"No screenshot {path}: take it with tools/screenshots/capture.py {name}")
    address = get_relative_url(path, page.url)
    # The size of the window in capture.py: the page does not move when the image arrives
    return (
        f'<a class="soaig-shot__{scheme}" href="{address}">'
        f'<img src="{address}" alt="{html.escape(text)}" width="1280" height="800" loading="lazy"></a>'
    )


def on_page_content(content, page, config, **kwargs):
    def figure(match):
        name, text = match[1], " ".join(match[2].split())
        images = [_image(name, scheme, text, page, config.theme["language"]) for scheme in ("light", "dark")]
        return f'<figure class="soaig-shot">{"".join(images)}</figure>'

    return _MARKER.sub(figure, content)
