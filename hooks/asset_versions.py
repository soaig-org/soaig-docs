"""MkDocs hook: adds a hash of the content to the address of the stylesheets of the site.

GitHub Pages lets browsers keep a file for ten minutes. Without this hook, a visitor who comes
back right after a change gets the new page with the old stylesheet.
"""

import hashlib
import pathlib


def on_config(config, **kwargs):
    for index, path in enumerate(config.extra_css):
        source = pathlib.Path(config.docs_dir, path)
        if source.is_file():
            digest = hashlib.sha256(source.read_bytes()).hexdigest()[:8]
            config.extra_css[index] = f"{path}?v={digest}"
    return config
