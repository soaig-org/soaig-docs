"""MkDocs hook: no-break space before the French punctuation signs (: ; ? ! %).

The Markdown files keep a plain space, easier to type; without this hook a line could start
with a colon on a narrow screen.
"""

import re

_SIGN = re.compile(r"""(?<=[\w)\]*`»%]) (?=[:;?!%](?:[\s".,)]|$))""", re.M)


def on_page_markdown(markdown, page, config, **kwargs):
    if config.theme["language"] == "fr":
        return _SIGN.sub("\u00a0", markdown)
    return markdown
