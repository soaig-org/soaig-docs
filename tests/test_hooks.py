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
            parent=SimpleNamespace(title=section),
            is_homepage=section is None,
            canonical_url=f"https://example.org/{title}/",
            meta={"description": f"About {title}."},
        )

    site = SimpleNamespace(
        site_name="Soaig", site_url="https://example.org/", repo_url="https://example.org/code", site_dir=tmp_path
    )
    pages = [page("home", None), page("start", "Guides"), page("security", "Reference")]
    llms.on_nav(SimpleNamespace(pages=pages), SimpleNamespace(theme={"language": "en"}))
    llms.on_nav(SimpleNamespace(pages=[page("accueil", None)]), SimpleNamespace(theme={"language": "fr"}))
    llms.on_post_build(site)

    summary = (tmp_path / "llms.txt").read_text(encoding="utf-8")
    assert "## Guides\n\n- [start](https://example.org/start/): About start.\n\n## Reference" in summary
    assert "[home]" not in summary
    assert "accueil" not in summary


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
    content = _abaques(_run(_measure(rps=900), _measure(rps=600, tls="keep-alive")), _run(_measure(rps=1000)))
    assert [measure.get("rps_without_tls") for measure in abaques.latest(content)] == [900, None]


def test_measurements_are_shown_in_each_language(monkeypatch, tmp_path):
    path = tmp_path / "abaques.json"
    path.write_text(
        abaques.dump(_abaques(_run(_measure(rps=12345, memory_mb=99), _measure(plugins=[*"abcdefghi", "waf"])))),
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
