#!/usr/bin/env python3
"""Tells the search engines of indexnow.org, such as Bing, which pages changed.

Usage: git diff --name-only <before> <after> | tools/indexnow.py

The key of docs/indexnow.txt is public by design: it only proves that who sends the addresses
can also write on the site.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

HOST = "soaig.org"
KEY = Path(__file__).parents[1] / "docs/indexnow.txt"
_PAGE = re.compile(r"docs/(?P<name>.+?)(?P<french>\.fr)?\.md")


def address(path):
    """Address of the page written in a file of docs/; None for any other file."""
    if not (page := _PAGE.fullmatch(path)):
        return None
    folder = "" if page["name"] == "index" else f"{page['name']}/"
    return f"https://{HOST}/{'fr/' if page['french'] else ''}{folder}"


def submit(addresses):
    body = {
        "host": HOST,
        "key": KEY.read_text(encoding="utf-8").strip(),
        "keyLocation": f"https://{HOST}/{KEY.name}",
        "urlList": addresses,
    }
    request = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.status


if __name__ == "__main__":
    changed = sorted(filter(None, map(address, sys.stdin.read().splitlines())))
    if changed:
        print(f"{len(changed)} pages sent, answer {submit(changed)}")
