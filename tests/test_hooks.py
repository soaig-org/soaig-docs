"""Unit tests of the MkDocs hooks (hooks/)."""

import io
import json
import subprocess
import sys
from types import SimpleNamespace

import abaques
import asset_versions
import french_spacing
import llms
import markdown_copies
import plugins
import project_stats
import pytest
import screenshots
import seo
import source_maps
import tables

import diagrams


def config(language):
    return SimpleNamespace(theme={"language": language})


@pytest.mark.parametrize(
    ("count", "expected"),
    [(None, None), (0, "0"), (950, "950"), (1_000, "1k"), (3_849, "3.8k"), (999_999, "999.9k"), (1_200_000, "1.2M")],
)
def test_counts_are_short_and_rounded_down(count, expected):
    assert project_stats.short(count) == expected


def test_french_punctuation_gets_a_no_break_space():
    markdown = "Prêt ? Oui : `a` ; 95 % !"
    assert french_spacing.on_page_markdown(markdown, None, config("fr")) == (
        "Prêt\u00a0? Oui\u00a0: `a`\u00a0; 95\u00a0%\u00a0!"
    )
    assert french_spacing.on_page_markdown(markdown, None, config("en")) == markdown


def test_diagram_is_in_the_language_of_the_page():
    marker = "<!-- diagram: one-door -->"
    english = diagrams.on_page_content(marker, None, config("en"))
    french = diagrams.on_page_content(marker, None, config("fr"))
    assert "Partners" in english
    assert "Partenaires" in french
    assert "{{" not in english + french


def test_unknown_diagram_stops_the_build():
    with pytest.raises(ValueError, match="No diagram named nothing"):
        diagrams.on_page_content("<!-- diagram: nothing -->", None, config("en"))


def test_screenshot_exists_in_each_color_scheme():
    page = SimpleNamespace(url="fr/portal/")
    html = screenshots.on_page_content('<!-- screenshot: fleet | La "flotte" -->', page, config("fr"))
    for scheme in ("light", "dark"):
        assert f'class="soaig-shot__{scheme}" href="../../assets/portal/fr/fleet-{scheme}.webp"' in html
    assert html.count('alt="La &quot;flotte&quot;"') == 2


def test_missing_screenshot_stops_the_build():
    with pytest.raises(ValueError, match="No screenshot assets/portal/en/nothing"):
        screenshots.on_page_content("<!-- screenshot: nothing | Nothing -->", SimpleNamespace(url=""), config("en"))


PLUGIN = {
    "category": "authentication",
    "scopes": ["global", "consumer"],
    "protocols": ["http", "grpc"],
    "summary": {"en": "Checks <keys>.", "fr": "Vérifie les <clés>."},
    "logo": {"tint": "M1 1z", "line": "M2 2z"},
    "bundled": True,
    "settings": [],
}


def _setting(**values):
    return {"name": "size", "required": False, "description": {"en": "Largest size.", "fr": "Taille."}} | values


@pytest.fixture
def known_plugins(monkeypatch):
    known = {"keys": PLUGIN | {"settings": [_setting(type="integer", minimum=1, required=True)]}}
    monkeypatch.setattr(plugins, "_plugins", lambda: known)
    return known


def test_plugins_of_a_chapter_lead_to_their_page(known_plugins):
    html = plugins.on_page_markdown("<!-- plugins: access -->", None, config("fr"))
    assert '<li id="keys"><a href="access/#keys"><svg' in html
    assert "<span>Vérifie les &lt;clés&gt;.</span>" in html


def test_plugin_tells_what_it_does_and_where_it_applies(known_plugins):
    text = plugins.on_page_markdown("<!-- plugin: keys -->", None, config("en"))
    assert text.startswith("Checks <keys>.\n\nApplies to: workspace, consumer. Protocols: HTTP, gRPC.")
    assert "In the image of the gateway." in text


def test_plugin_out_of_the_image_leads_to_the_marketplace(known_plugins):
    known_plugins["keys"]["bundled"] = False
    text = plugins.on_page_markdown("<!-- plugin: keys -->", None, config("fr"))
    assert "À [installer depuis la marketplace](../marketplace.md#installer-un-plugin)." in text


def test_settings_are_a_table_in_the_language_of_the_page(known_plugins):
    marker = "<!-- settings: keys -->"
    english = plugins.on_page_markdown(marker, None, config("en")).splitlines()
    assert english[0] == "| Setting | Values | Default | Meaning |"
    assert english[2] == "| `size` | integer, 1 or more | required | Largest size |"
    assert plugins.on_page_markdown(marker, None, config("fr")).endswith(
        "| `size` | entier, 1 ou plus | obligatoire | Taille |"
    )


@pytest.mark.parametrize(
    ("setting", "values", "default"),
    [
        ({"type": "string"}, "text", ""),
        ({"type": "boolean", "default": False}, "`true` or `false`", "`false`"),
        ({"type": "integer", "minimum": 0, "maximum": 9, "default": 0}, "integer, 0 to 9", "`0`"),
        ({"type": "number", "exclusiveMinimum": 0, "maximum": 1}, "number, above 0, 1 at most", ""),
        ({"type": "array", "maxItems": 4}, "list, 4 at most", ""),
        ({"type": "string", "values": ["a", "b"], "default": "a"}, "`a`, `b`", "`a`"),
        ({"type": "array", "values": ["a", "b"], "default": ["a", "b"]}, "list: `a`, `b`", "`a`, `b`"),
    ],
)
def test_setting_shows_the_values_it_accepts(known_plugins, setting, values, default):
    known_plugins["keys"]["settings"] = [_setting(**setting)]
    table = plugins.on_page_markdown("<!-- settings: keys -->", None, config("en"))
    assert table.splitlines()[2] == f"| `size` | {values} | {default} | Largest size |"


def test_title_of_a_plugin_gets_its_logo(known_plugins):
    html = plugins.on_page_content('<h2 id="keys">keys<a></a></h2><h2 id="other">other</h2>', None, config("en"))
    assert html.startswith('<h2 id="keys"><svg class="soaig-plugin-logo"')
    assert html.endswith('</svg>keys<a></a></h2><h2 id="other">other</h2>')


@pytest.mark.parametrize("marker", ["<!-- settings: nothing -->", "<!-- plugins: nothing -->"])
def test_unknown_plugin_or_chapter_stops_the_build(marker):
    with pytest.raises(ValueError, match="nothing"):
        plugins.on_page_markdown(marker, None, config("en"))


def _table(headers, *rows):
    head = "".join(f"<th>{header}</th>" for header in headers)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    table = f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"
    return tables.on_page_content(table, None, None)


def test_status_of_a_feature_is_a_badge():
    html = _table(["Feature", "Status"], ["Routing", "Available"], ["WAF", "Planned"])
    assert '<span class="soaig-badge soaig-badge--ready">Available</span>' in html
    assert '<span class="soaig-badge">Planned</span>' in html


def test_cells_repeat_their_header_for_small_screens():
    html = _table(["Setting", "Default"], ["<code>leeway</code>", "10"])
    assert "soaig-table--settings" in html
    assert '<td role="cell" data-label="Default">10</td>' in html
    assert '<td role="cell"><code>leeway</code></td>' in html


def test_questions_of_the_faq_are_read_as_text():
    page = SimpleNamespace(meta={})
    html = '<details class="question"><summary>Is it <b>free</b>?</summary><p>Yes &amp; open.</p></details>'
    seo.on_page_content(html, page)
    assert page.meta["faq"] == [{"question": "Is it free ?", "answer": "Yes & open."}]


def test_breadcrumb_goes_through_the_page_above():
    def page(url, title, parent="Extend"):
        return SimpleNamespace(url=url, title=title, parent=parent, canonical_url=f"https://example.org/{url}")

    home, catalog, access = (
        page("fr/", "Accueil", None),
        page("fr/plugins/", "Plugins"),
        page("fr/plugins/access/", "Accès"),
    )
    nav = SimpleNamespace(pages=[home, catalog, access])

    def titles(current):
        return [title for title, _ in seo.on_page_context({}, current, None, nav)["breadcrumb"]]

    assert titles(access) == ["Plugins", "Accès"]
    assert titles(catalog) == ["Plugins"]


def test_stylesheet_address_changes_with_its_content(tmp_path):
    stylesheet = tmp_path / "theme.css"

    def address(content):
        stylesheet.write_text(content, encoding="utf-8")
        site = SimpleNamespace(docs_dir=tmp_path, extra_css=["theme.css", "https://example.org/other.css"])
        return asset_versions.on_config(site).extra_css

    first, other = address("a {}")
    assert first.startswith("theme.css?v=")
    assert first == address("a {}")[0] != address("b {}")[0]
    assert other == "https://example.org/other.css"


def test_summary_for_assistants_lists_the_english_pages_by_section(tmp_path):
    def page(title, section):
        return SimpleNamespace(
            title=title,
            ancestors=[SimpleNamespace(title=section)],
            is_homepage=section is None,
            canonical_url=f"https://example.org/{title}/",
            meta={"description": f"About {title}.", "copy": f"# {title}\n"},
        )

    site = SimpleNamespace(
        site_name="Soaig", site_url="https://example.org/", repo_url="https://example.org/code", site_dir=tmp_path
    )
    pages = [page("home", None), page("start", "Guides"), page("security", "Reference")]
    llms.on_nav(SimpleNamespace(pages=pages), SimpleNamespace(theme={"language": "en"}))
    llms.on_nav(SimpleNamespace(pages=[page("accueil", None)]), SimpleNamespace(theme={"language": "fr"}))
    llms.on_post_build(site)

    summary = (tmp_path / "llms.txt").read_text(encoding="utf-8")
    assert "## Guides\n\n- [start](https://example.org/start/index.md): About start.\n\n## Reference" in summary
    assert "[home]" not in summary
    assert "accueil" not in summary
    assert (tmp_path / "llms-full.txt").read_text(encoding="utf-8") == "# home\n\n# start\n\n# security\n"


@pytest.mark.parametrize(
    ("html", "expected"),
    [
        ('<h2 id="a">Title<a class="headerlink" href="#a">&para;</a></h2>', "## Title"),
        ("<p>One <em>two</em>,<br><strong>three</strong>.</p>", "One *two*, **three**."),
        ('<p><a href="../faq/#why"><code>waf</code></a></p>', "[`waf`](https://example.org/faq/#why)"),
        ("<p><strong>API</strong><code>jwt</code></p>", "**API** `jwt`"),
        ("<ol><li><p>One</p><ul><li>Two</li></ul></li><li>Three</li></ol>", "1. One\n\n   - Two\n2. Three"),
        ("<table><tr><th>A</th></tr><tr><td><code>b|c</code></td></tr></table>", "| A |\n| --- |\n| `b\\|c` |"),
        (
            '<div class="language-yaml highlight"><pre><code>a:\n  <i>b</i>\n</code></pre></div>',
            "```yaml\na:\n  b\n```",
        ),
        ('<div class="language-text highlight"><pre>a</pre></div>', "```\na\n```"),
        ('<div class="admonition"><p class="admonition-title">Note</p><p>Text</p></div>', "> **Note**\n>\n> Text"),
        ("<details><summary>Why?</summary><p>So.</p></details>", "**Why?**\n\nSo."),
        ('<svg role="img" aria-label="A to B"><text>A</text></svg>', "*A to B*"),
        (
            '<p><svg><path/></svg> Icon <img src="i.png" alt="An image"></p>',
            "Icon ![An image](https://example.org/page/i.png)",
        ),
        ("<dl><dt>GET</dt><dd>10</dd></dl>", "- GET:\n  - 10"),
        ('<form hidden><p>No</p></form><div aria-hidden="true">No</div><p>Yes</p>', "Yes"),
    ],
)
def test_a_page_is_copied_in_markdown(html, expected):
    assert markdown_copies.convert(html, "https://example.org/page/") == expected


def test_a_page_that_is_not_well_formed_is_refused():
    with pytest.raises(ValueError, match="</div> closes <p>"):
        markdown_copies.convert("<div><p></div>", "https://example.org/")


def test_the_copy_is_next_to_the_page_with_its_address(tmp_path):
    page = SimpleNamespace(
        meta={"title": 'The "door"', "description": "About it."},
        canonical_url="https://example.org/door/",
        file=SimpleNamespace(abs_dest_path=str(tmp_path / "door/index.html")),
    )
    assert markdown_copies.on_page_content("<p>Open</p>", page) == "<p>Open</p>"
    assert markdown_copies.on_post_page("html", page) == "html"
    assert (tmp_path / "door/index.md").read_text(encoding="utf-8") == (
        '---\ntitle: "The \\"door\\""\ndescription: "About it."\nurl: "https://example.org/door/"\n---\n\nOpen\n'
    )


def test_source_maps_are_not_published(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets/bundle.js").touch()
    (tmp_path / "assets/bundle.js.map").touch()
    source_maps.on_post_build({"site_dir": tmp_path})
    assert [path.name for path in tmp_path.rglob("*.*")] == ["bundle.js"]


def _stats_site(language="en"):
    return SimpleNamespace(
        theme={"language": language}, extra={"github_repo": "org/core", "docker_images": ["org/gateway", "org/plane"]}
    )


@pytest.fixture
def network(monkeypatch):
    """Answers of GitHub and Docker Hub by address; any other address is out of reach."""
    answers, requests = {}, []

    def urlopen(request, timeout):
        requests.append(request)
        if request.full_url not in answers:
            raise OSError("unreachable")
        return io.BytesIO(json.dumps(answers[request.full_url]).encode())

    monkeypatch.setattr(project_stats.urllib.request, "urlopen", urlopen)
    project_stats._stats.cache_clear()
    yield SimpleNamespace(answers=answers, requests=requests)
    project_stats._stats.cache_clear()


def test_counters_are_read_once_and_pulls_are_added_up(network, monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "from-the-workflow")
    network.answers.update(
        {
            "https://api.github.com/repos/org/core": {"stargazers_count": 1_500, "forks_count": 3},
            "https://api.github.com/repos/org/core/releases/latest": {"tag_name": "v0.1.0"},
            "https://hub.docker.com/v2/repositories/org/gateway/": {"pull_count": 40},
            "https://hub.docker.com/v2/repositories/org/plane/": {"pull_count": 2},
        }
    )
    context = project_stats.on_page_context({}, None, _stats_site(), None)
    html = project_stats.on_page_markdown("<!-- project-stats -->", None, _stats_site("fr"))

    assert context["stats"] == {"stars": "1.5k", "forks": "3", "release": "v0.1.0", "pulls": "42"}
    assert "étoiles GitHub" in html
    assert 'href="https://github.com/org/core/releases"' in html
    assert len(network.requests) == 4
    sent_to = {request.host for request in network.requests if request.has_header("Authorization")}
    assert sent_to == {"api.github.com"}


def test_counters_out_of_reach_are_not_made_up(network):
    html = project_stats.on_page_markdown("<!-- project-stats -->", None, _stats_site())
    assert html.count("Soon") == 2
    assert "hub.docker.com" not in html
    assert project_stats.on_page_markdown("No counter", None, _stats_site()) == "No counter"


def _dates_of(path):
    page = SimpleNamespace(meta={}, file=SimpleNamespace(abs_src_path=str(path)))
    seo.on_page_markdown("", page)
    return page.meta


def test_dates_of_a_page_are_its_first_and_last_commits(monkeypatch):
    log = SimpleNamespace(stdout="2026-03-01T10:00:00Z\n2026-02-01T10:00:00Z\n2026-01-01T10:00:00Z\n")
    monkeypatch.setattr(seo.subprocess, "run", lambda *args, **options: log)
    assert _dates_of("dated.md") == {"date_published": "2026-01-01T10:00:00Z", "date_modified": "2026-03-01T10:00:00Z"}


def test_page_without_history_has_no_date(monkeypatch):
    def fail(*args, **options):
        raise subprocess.CalledProcessError(128, "git")

    monkeypatch.setattr(seo.subprocess, "run", fail)
    assert _dates_of("unknown.md") == {}


def _measure(**fields):
    measure = {"cpus": 1, "connections": 64, "routes": 100, "plugins": [], "request": "GET", "tls": "off"}
    return {**measure, "rps": 1000, "p50_ms": 1.0, "p99_ms": 2.5, "errors": 0, **fields}


def _run(*measures, **fields):
    run = {"version": "1.0.0", "commit": "abc", "date": "2026-01-01", "machine": "Mac", "arch": "arm64"}
    return {**run, **fields, "measures": list(measures)}


def _abaques(*runs):
    return {"format": 1, "reference_machine": "Mac", "runs": list(runs)}


def _without(measure, *names):
    return {name: value for name, value in measure.items() if name not in names}


@pytest.mark.parametrize(
    "content",
    [
        {**_abaques(), "format": 2},
        {**_abaques(), "comment": "unknown field"},
        _abaques(_without(_run(), "commit")),
        _abaques(_run(date="yesterday")),
        _abaques(_run(_measure(rps="fast"))),
        _abaques(_run(_measure(rps=0))),
        _abaques(_run(_measure(tls="maybe"))),
        _abaques(_run(_measure(tls="keep-alive"))),
        _abaques(_run(_without(_measure(), "p99_ms"))),
        _abaques(_run(_without(_measure(), "rps", "p50_ms", "p99_ms", "errors"))),
    ],
)
def test_measurements_out_of_the_format_are_refused(content):
    with pytest.raises(ValueError):
        abaques.check(content)


def test_the_last_test_counts_on_the_machine_of_reference():
    content = _abaques(
        _run(_measure(rps=1000), _measure(cpus=4, rps=3000)),
        _run(_measure(rps=1500), version="1.1.0"),
        _run(_measure(rps=9000), machine="Another"),
    )
    assert [(measure["rps"], measure["version"]) for measure in abaques.latest(content)] == [
        (1500, "1.1.0"),
        (3000, "1.0.0"),
    ]


def test_the_cost_of_tls_is_compared_in_the_same_test():
    content = _abaques(_run(_measure(rps=1000)), _run(_measure(rps=900), _measure(rps=600, tls="keep-alive")))
    assert [(measure["rps"], measure.get("rps_without_tls")) for measure in abaques.latest(content)] == [
        (1000, None),
        (600, 900),
    ]


def test_measurements_are_shown_in_each_language(monkeypatch, tmp_path):
    path = tmp_path / "abaques.json"
    memory = {**_without(_measure(), "rps", "p50_ms", "p99_ms", "errors"), "memory_mb": 99}
    path.write_text(
        abaques.dump(_abaques(_run(_measure(rps=12345), _measure(plugins=[*"abcdefghi", "waf"]), memory))),
        encoding="utf-8",
    )
    monkeypatch.setattr(abaques, "PATH", path)

    def render(html, language):
        return abaques.on_page_content(html, None, SimpleNamespace(theme={"language": language}))

    assert json.loads(render("<!-- abaques: json -->", "en"))[0]["rps"] == 12345
    assert render("<!-- abaques: reference -->", "en") == "12,345"
    table = render("<!-- abaques: throughput --><!-- abaques: memory -->", "fr")
    assert "<td>9 plugins, <code>waf</code> (GET)</td>" in table
    assert "12\u202f345" in table
    assert "2,5\u00a0ms" in table
    assert "99\u00a0Mo" in table
    assert render("No measurement", "en") == "No measurement"


def test_a_performance_test_is_added_to_the_measurements(tmp_path):
    path = tmp_path / "abaques.json"
    path.write_text(abaques.dump(_abaques()), encoding="utf-8")
    tool = [sys.executable, "tools/abaques.py", "--version", "1.0.0", "--commit", "abc", "--date", "2026-01-01"]
    tool += ["--machine", "Mac", "--arch", "arm64", "--file", str(path)]

    def add(output):
        return subprocess.run(
            tool, input=output, text=True, cwd=abaques.PATH.parents[1], capture_output=True
        ).returncode

    assert add(f"1 worker\nMEASURE {json.dumps(_measure())}\n") == 0
    expected = _abaques(_run(_measure()))
    assert json.loads(path.read_text(encoding="utf-8")) == expected
    assert add("nothing measured") != 0
    assert add('MEASURE {"rps": 1}') != 0
    assert json.loads(path.read_text(encoding="utf-8")) == expected
