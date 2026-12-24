"""Tests of tools/indexnow.py."""

import importlib.util
import json
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import pytest

_SPEC = importlib.util.spec_from_file_location("indexnow", Path(__file__).parents[1] / "tools/indexnow.py")
indexnow = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(indexnow)


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("docs/index.md", "https://soaig.org/"),
        ("docs/index.fr.md", "https://soaig.org/fr/"),
        ("docs/plugins/ai.md", "https://soaig.org/plugins/ai/"),
        ("docs/plugins/ai.fr.md", "https://soaig.org/fr/plugins/ai/"),
        ("docs/robots.txt", None),
        ("README.md", None),
    ],
)
def test_only_the_pages_have_an_address(path, expected):
    assert indexnow.address(path) == expected


def test_the_key_sent_is_the_one_of_the_site(monkeypatch):
    sent = []

    def urlopen(request, timeout):
        sent.append(json.loads(request.data))
        return nullcontext(SimpleNamespace(status=200))

    monkeypatch.setattr(indexnow.urllib.request, "urlopen", urlopen)
    assert indexnow.submit(["https://soaig.org/faq/"]) == 200
    published = Path(__file__).parents[1] / "site" / sent[0]["keyLocation"].removeprefix("https://soaig.org/")
    assert published.read_text(encoding="utf-8").strip() == sent[0]["key"]
    assert sent[0]["urlList"] == ["https://soaig.org/faq/"]
