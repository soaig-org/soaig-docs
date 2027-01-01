"""Checks of the built site (site/, written by `mkdocs build`)."""

import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

import pytest

ROOT = Path(__file__).parents[1]
SITE = ROOT / "site"
ORIGIN = "https://soaig.org/"
PAGES = sorted(path for path in SITE.rglob("index.html"))


class Page(HTMLParser):
    """What the checks need of an HTML page."""

    def __init__(self, path):
        super().__init__()
        self.url = ORIGIN + path.parent.relative_to(SITE).as_posix().removeprefix(".")
        self.url = self.url.rstrip("/") + "/"
        self.title, self.meta, self.canonical = "", {}, None
        self.ids, self.links, self.headings, self.images_without_text = set(), [], 0, []
        self.structured_data = []
        self._inside = None
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if "id" in attributes:
            self.ids.add(attributes["id"])
        if tag == "h1":
            self.headings += 1
        elif tag == "img" and "alt" not in attributes:
            self.images_without_text.append(attributes.get("src"))
        elif tag == "meta" and "name" in attributes:
            self.meta[attributes["name"]] = attributes.get("content")
        elif tag == "link" and attributes.get("rel") == "canonical":
            self.canonical = attributes["href"]
        self.links += [attributes[name] for name in ("href", "src") if attributes.get(name)]
        if tag == "title" and not self.title:
            self._inside = "title"
        elif tag == "script" and attributes.get("type") == "application/ld+json":
            self._inside = "data"

    def handle_data(self, data):
        if self._inside == "title":
            self.title += data
        elif self._inside == "data":
            self.structured_data.append(json.loads(data))

    def handle_endtag(self, tag):
        self._inside = None


@pytest.fixture(scope="session")
def pages():
    assert PAGES, "Build the site first: uv run mkdocs build --strict"
    return {page.url: page for page in map(Page, PAGES)}


def test_every_page_is_in_the_sitemap(pages):
    sitemap = ElementTree.parse(SITE / "sitemap.xml")
    addresses = [node.text for node in sitemap.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    assert sorted(addresses) == sorted(pages)


def test_every_page_has_its_own_metadata(pages):
    for url, page in pages.items():
        assert page.canonical == url
        assert page.headings == 1, url
        assert len(page.title) <= 60, page.title
        assert 60 <= len(page.meta["description"]) <= 160, url
        assert page.structured_data, url
    for values in ([page.title for page in pages.values()], [page.meta["description"] for page in pages.values()]):
        assert len(values) == len(set(values))


def test_every_image_has_a_text(pages):
    assert not {url: page.images_without_text for url, page in pages.items() if page.images_without_text}


def test_internal_links_lead_somewhere(pages):
    broken = []
    for url, page in pages.items():
        for link in page.links:
            target = urlsplit(urljoin(url, link))
            if f"{target.scheme}://{target.netloc}/" != ORIGIN:
                continue
            address = ORIGIN + unquote(target.path).lstrip("/")
            if address in pages:
                fragment = unquote(target.fragment)
                # "__" anchors belong to the scripts of the theme
                if fragment and not fragment.startswith("__") and fragment not in pages[address].ids:
                    broken.append((url, link))
            elif not (SITE / address.removeprefix(ORIGIN)).is_file():
                broken.append((url, link))
    assert not broken


def test_sources_of_the_theme_are_not_published():
    published = {path.suffix for path in SITE.rglob("*") if path.is_file()}
    assert not published & {".py", ".map"}
    assert not (SITE / "diagrams").exists()


def test_every_page_has_its_copy_in_markdown():
    assert sorted(SITE.rglob("*.md")) == [path.with_suffix(".md") for path in PAGES]
    for path in PAGES:
        article = path.read_text(encoding="utf-8").partition("<article")[2].partition("</article>")[0]
        copy = path.with_suffix(".md").read_text(encoding="utf-8")
        text = re.sub(r"^ *```.*?^ *```$|`[^`\n]*`", "", copy, flags=re.M | re.S)
        assert not re.search(r"<!--|</?\w+[ >]", text), path
        # Nothing is lost: titles, samples and tables are as many as in the page
        assert len(re.findall(r"^#+ ", text, re.M)) == len(re.findall(r"<h[1-6]", article)), path
        assert len(re.findall(r"^ *```", copy, re.M)) == 2 * article.count("<pre"), path
        assert len(re.findall(r"^[ >]*\| ---", copy, re.M)) == article.count("<table"), path


def test_every_language_shows_the_same_commands():
    """A sample changed in one language only is a mistake that nobody sees."""
    block = re.compile(r"^```(?:bash|yaml)\n(.*?)^```", re.M | re.S)

    def samples(path):
        without_comments = re.sub(r"\s*#.*", "", "\n".join(block.findall(path.read_text(encoding="utf-8"))))
        return without_comments.split()

    for french in (ROOT / "docs").rglob("*.fr.md"):
        english = french.with_name(french.name.replace(".fr.md", ".md"))
        assert samples(english) == samples(french), english.name


def test_quick_start_names_a_single_version():
    page = (ROOT / "docs/getting-started.md").read_text(encoding="utf-8")
    compose = (SITE / "compose.yaml").read_text(encoding="utf-8")
    assert len(set(re.findall(r"ghcr.io/soaig-org/soaig-[a-z-]+:(\S+)", page + compose))) == 1


def test_the_first_address_of_the_compose_file_still_answers():
    assert (SITE / "assets/quick-start/compose.yaml").read_bytes() == (SITE / "compose.yaml").read_bytes()


CALCULATOR = {
    "requests": 1000,
    "period": 1,
    "peak": 10,
    "size": 5,
    "plugins": "",
    "waf": 0,
    "body": "GET",
    "tls": "",
    "connections": 10,
    "cpus": 1,
    "speed": 100,
    "use": 50,
    "spare": 1,
}


def _measure(rps, plugins=(), tls="off", cpus=1):
    measure = {"rps": rps, "plugins": list(plugins), "request": "GET", "tls": tls, "cpus": cpus}
    return measure | {"memory_mb": 200 * cpus + 100 * ("waf" in plugins), "rps_without_tls": 10_000}


def _estimate(measures, invalid=None, **values):
    command = ["node", ROOT / "tests/calculator.js", SITE / "sizing/index.html"]
    content = json.dumps({"values": CALCULATOR | values, "measures": measures, "invalid": invalid})
    return json.loads(subprocess.run(command, input=content, text=True, capture_output=True, check=True).stdout)


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ({}, {"busy": "0.1", "gateways": "2", "load": "5%", "network": "40 Mbit/s", "each": "1 CPU, 512 MB"}),
        ({"requests": 86_400_000, "period": 86_400}, {"rps": "10,000", "busy": "1", "gateways": "3"}),
        ({"requests": 10_000, "speed": 50}, {"busy": "2", "gateways": "5"}),
        # The WAF costs 10 times a request, for half of them
        ({"waf": 50}, {"busy": "0.6", "gateways": "3", "each": "1 CPU, 768 MB"}),
        # TLS doubles the cost, and one request in ten pays the handshake, 8 times a request
        ({"tls": "yes"}, {"busy": "0.28"}),
        # A gateway of 2 CPUs takes the measure with 4, where each one serves half
        ({"cpus": 2, "requests": 10_000}, {"busy": "2", "gateways": "3"}),
        ({"cpus": 4}, {"each": "4 CPU, 1,792 MB"}),
    ],
)
def test_the_calculator_follows_its_formula(values, expected):
    measures = [
        _measure(10_000),
        _measure(20_000, cpus=4),
        _measure(1_000, ["waf"]),
        _measure(5_000, tls="keep-alive"),
        _measure(1_000, tls="new-connection"),
    ]
    assert expected.items() <= _estimate(measures, **values).items()


def test_every_choice_of_the_calculator_was_measured():
    page = (SITE / "sizing/index.html").read_text(encoding="utf-8")
    choices = re.search(r'<select name="plugins">(.*?)</select>', page, re.S)[1]
    for plugins in re.findall(r'<option value="([^"]*)"', choices):
        for cpus in (1, 2, 4):
            for body in ("GET", "POST-1", "POST-10"):
                result = _estimate(None, plugins=plugins, cpus=cpus, body=body, waf=100)
                assert int(result["gateways"]) >= 2


def test_the_calculator_names_the_refused_field():
    assert _estimate(None, invalid=" Requests ")["message"] == "Requests"


@pytest.mark.parametrize(("page", "label"), [("features", "Demo"), ("fr/features", "Démo")])
def test_the_header_opens_the_live_demo(page, label):
    header = re.search(r"<header.*?</header>", (SITE / page / "index.html").read_text(encoding="utf-8"), re.S)[0]

    badge = re.search(r'<a href="https://demo\.soaig\.org/"[^>]*><svg.*?</svg>([^<]*)</a>', header)

    assert badge[1] == label


@pytest.mark.parametrize(("home", "search"), [("index.html", "Search"), ("fr/index.html", "Recherche")])
def test_the_header_works_with_a_keyboard_and_a_screen_reader(home, search):
    header = re.search(r"<header.*?</header>", (SITE / home).read_text(encoding="utf-8"), re.S)[0]
    names = {"__drawer": "Menu", "__search": search}
    for toggle, name in names.items():
        button = re.search(rf'<label class="md-header__button[^>]*for="{toggle}"[^>]*>', header)[0]
        for attribute in ('role="button"', 'tabindex="0"', 'aria-expanded="false"', f'aria-label="{name}"'):
            assert attribute in button
    assert f'role="dialog" aria-label="{search}"' in header


def _star(page="index.html", **visit):
    command = ["node", ROOT / "tests/star.js", SITE / page]
    return json.loads(
        subprocess.run(command, input=json.dumps(visit), text=True, capture_output=True, check=True).stdout
    )


@pytest.mark.parametrize("page", ["index.html", "fr/features/index.html"])
def test_a_star_is_suggested_after_one_minute(page):
    assert _star(page, seconds=59)["shown"] == 0
    assert _star(page, seconds=300) == {"shown": 1, "reading": "60", "answered": "shown"}


def test_the_minute_goes_on_from_page_to_page():
    assert _star(seconds=10, reading="50")["shown"] == 1


@pytest.mark.parametrize("reason", [{"answered": "shown"}, {"hidden": True}, {"typing": True}, {"menu": True}])
def test_a_star_is_not_suggested(reason):
    assert _star(seconds=300, **reason)["shown"] == 0


def test_a_key_pressed_when_the_star_appears_does_not_open_github():
    dialog = re.search(r"<dialog.*?</dialog>", (SITE / "index.html").read_text(encoding="utf-8"), re.S)[0]
    assert re.findall(r"<(\w+)[^>]* autofocus", dialog) == ["h2"]


def test_the_page_not_found_suggests_no_star():
    assert "soaig-star" not in (SITE / "404.html").read_text(encoding="utf-8").partition("<body")[2]


@pytest.mark.parametrize("name", ["performance-waf", "waf-engine"])
def test_a_chart_does_not_rely_on_its_colors(name):
    chart = (ROOT / f"diagrams/{name}.html").read_text(encoding="utf-8")
    for series, text in re.findall(r'<span class="soaig-chart__(\w+)">(.*?)</span>', chart):
        bars = re.findall(rf'<dd class="soaig-chart__{series}".*?</dd>', chart)
        assert bars
        assert all(f'<span class="soaig-read-out">{text}</span>' in bar for bar in bars)


def test_what_moves_alone_stops():
    for stylesheet in (ROOT / "docs/stylesheets").glob("*.css"):
        endless = re.findall(r"animation:[^;]*infinite", stylesheet.read_text(encoding="utf-8"))
        assert not endless, stylesheet.name


@pytest.mark.parametrize("home", ["index.html", "fr/index.html"])
def test_every_tab_has_its_icon(home):
    html = (SITE / home).read_text(encoding="utf-8")
    tabs = re.findall(r'<li class="md-tabs__item.*?</li>', html, re.S)
    assert tabs
    assert not [tab for tab in tabs if "md-tabs__icon" not in tab]


def test_every_plugin_is_documented(pages):
    plugins = json.loads((ROOT / "data/plugins.json").read_text(encoding="utf-8"))["plugins"]
    for language in ("", "fr/"):
        catalog = pages[f"{ORIGIN}{language}plugins/"]
        chapters = {link.partition("/#")[0] for link in catalog.links if link.partition("/#")[2] in plugins}
        documented = set().union(*(pages[f"{catalog.url}{chapter}/"].ids for chapter in chapters))
        assert set(plugins) <= catalog.ids & documented
    for path in (ROOT / "docs/plugins").glob("*.md"):
        text = path.read_text(encoding="utf-8")
        titles = [name for name in re.findall(r"^## (\S+)$", text, re.M) if name in plugins]
        for marker in ("plugin", "settings"):
            assert re.findall(rf"<!-- {marker}: (\S+) -->", text) == titles, path.name
