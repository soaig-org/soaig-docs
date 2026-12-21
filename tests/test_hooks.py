"""Unit tests of the MkDocs hooks (hooks/)."""

from types import SimpleNamespace

import french_spacing
import project_stats
import pytest
import seo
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
