"""MkDocs hook: marks up the tables of the pages for docs/stylesheets/tables.css.

- `soaig-table--settings` for the tables of settings (name, default value, meaning).
- `data-label` repeats the header in each cell: on a small screen, a row becomes a card.
- The status of a feature (last column) becomes a badge.
- The roles keep the meaning of the table for screen readers, whatever its display.
"""

import re

_TABLE = re.compile(r"<table>(.*?)</table>", re.S)
_ROW = re.compile(r"<tr>(.*?)</tr>", re.S)
_CELL = re.compile(r"<(t[hd])([^>]*)>(.*?)</\1>", re.S)

_SETTINGS = {"Setting", "Réglage"}
_STATUS = {"Status", "État", "Planned for", "Prévu pour"}
_READY = {"Available", "Disponible", "Done", "Fait"}
_CURRENT = {"In progress", "En cours"}


def _badge(value):
    state = " soaig-badge--ready" if value in _READY else " soaig-badge--current" if value in _CURRENT else ""
    return f'<span class="soaig-badge{state}">{value}</span>'


def _table(match):
    body = match[1]
    labels = [re.sub(r"<[^>]+>", "", cell[3]).strip() for cell in _CELL.finditer(_ROW.search(body)[1])]

    def row(found):
        cells = []
        for index, cell in enumerate(_CELL.finditer(found[1])):
            tag, attributes, content = cell[1], cell[2], cell[3].strip()
            if tag == "th":
                cells.append(f'<th role="columnheader"{attributes}>{content}</th>')
                continue
            if labels[index] in _STATUS and content:
                content = _badge(content)
            label = f' data-label="{labels[index]}"' if index else ""
            cells.append(f'<td role="cell"{label}{attributes}>{content}</td>')
        return f'<tr role="row">{"".join(cells)}</tr>'

    body = _ROW.sub(row, body)
    body = re.sub(r"<(thead|tbody)>", r'<\1 role="rowgroup">', body)
    kind = " soaig-table--settings" if labels[0] in _SETTINGS else ""
    kind += " soaig-table--status" if labels[-1] in _STATUS else ""
    return f'<table class="soaig-table{kind}" role="table" data-columns="{len(labels)}">{body}</table>'


def on_page_content(html, page, config, **kwargs):
    return _TABLE.sub(_table, html)
