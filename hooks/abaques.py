"""MkDocs hook: puts the measurements of data/abaques.json in the page of the calculator.

Each performance test adds a run to this file (tools/abaques.py). `<!-- abaques: json -->` becomes
the measurements that the calculator uses, `<!-- abaques: throughput -->` and `<!-- abaques: memory -->` the same
ones for the reader, and `<!-- abaques: reference -->` the throughput to which another machine is
compared. `<!-- abaques: tls-keep-alive -->` and `<!-- abaques: tls-new-connection -->` are the same with TLS.
"""

import datetime
import json
import pathlib
import re
import textwrap

PATH = pathlib.Path(__file__).resolve().parents[1] / "data/abaques.json"
_FORMAT = 1
_MARKER = re.compile(r"<!-- abaques: (json|throughput|memory|reference|tls-keep-alive|tls-new-connection) -->")

_RUN = {"version": str, "commit": str, "date": str, "machine": str, "arch": str, "measures": list}
_MEASURE = {"cpus": int, "connections": int, "routes": int, "plugins": list, "request": str, "tls": str}
_THROUGHPUT = {"rps": (int, float), "p50_ms": (int, float), "p99_ms": (int, float), "errors": int}
_OPTIONAL = {"memory_mb": (int, float)}
_REQUESTS = {
    "GET": ("GET", "GET"),
    "POST-1": ("POST, 1 JSON object", "POST, 1 objet JSON"),
    "POST-10": ("POST, 10 JSON objects", "POST, 10 objets JSON"),
}
_TLS = {
    "off": ("", ""),
    "off-new-connection": ("one connection per request", "une connexion par requête"),
    "keep-alive": ("TLS", "TLS"),
    "new-connection": ("TLS, one connection per request", "TLS, une connexion par requête"),
}
_COLUMNS = {
    "en": {"rps": "Requests per second", "p99_ms": "p99", "memory_mb": "Peak memory"},
    "fr": {"rps": "Requêtes par seconde", "p99_ms": "p99", "memory_mb": "Mémoire maximale"},
}
_UNITS = {
    "en": {"rps": "", "p99_ms": "\u00a0ms", "memory_mb": "\u00a0MB"},
    "fr": {"rps": "", "p99_ms": "\u00a0ms", "memory_mb": "\u00a0Mo"},
}
_HEADS = {"en": ("Plugins", "CPUs", "Version of Soaig"), "fr": ("Plugins", "CPU", "Version de Soaig")}
_NO_PLUGIN = {"en": "None", "fr": "Aucun"}


def _check(value, required, optional, where):
    missing, unknown = required.keys() - value.keys(), value.keys() - required.keys() - optional.keys()
    if missing or unknown:
        raise ValueError(f"{where}: missing {sorted(missing)}, unknown {sorted(unknown)}")
    for name, kind in (required | optional).items():
        if name in value and (not isinstance(value[name], kind) or isinstance(value[name], bool)):
            raise ValueError(f"{where}: wrong type for {name}")


def _check_measure(measure, where):
    required = _MEASURE | (_THROUGHPUT if "rps" in measure else {})
    _check(measure, required, _OPTIONAL, where)
    if "rps" not in measure and "memory_mb" not in measure:
        raise ValueError(f"{where}: rps or memory_mb expected")
    if measure["request"] not in _REQUESTS or measure["tls"] not in _TLS:
        raise ValueError(f"{where}: unknown request or tls")
    if any(measure.get(name, 1) <= 0 for name in ("cpus", "connections", "routes", "rps", "memory_mb")):
        raise ValueError(f"{where}: a number above zero expected")


def _without_tls(run, measure):
    """The same measure without TLS, in the same run: another load generator gives other numbers."""
    same = {name: measure[name] for name in ("cpus", "plugins", "request")} | {"tls": "off"}
    return next((other for other in run["measures"] if "rps" in other and same.items() <= other.items()), None)


def check(abaques):
    """Raises ValueError when the content does not follow the format."""
    _check(abaques, {"format": int, "reference_machine": str, "runs": list}, {}, "abaques")
    if abaques["format"] != _FORMAT:
        raise ValueError(f"abaques: format {_FORMAT} expected")
    for index, run in enumerate(abaques["runs"]):
        where = f"run {index + 1}"
        _check(run, _RUN, {}, where)
        datetime.date.fromisoformat(run["date"])
        for position, measure in enumerate(run["measures"]):
            _check_measure(measure, f"{where}, measure {position + 1}")
            if "rps" in measure and not _without_tls(run, measure):
                raise ValueError(f"{where}, measure {position + 1}: the same measure without TLS expected in this run")


def load():
    abaques = json.loads(PATH.read_text(encoding="utf-8"))
    check(abaques)
    return abaques


def dump(abaques):
    """One measure per line, so that the change of a run is easy to review."""
    lines = json.dumps({**abaques, "runs": []}, indent=2, ensure_ascii=False).removesuffix("[]\n}")
    runs = []
    for run in abaques["runs"]:
        head = json.dumps({**run, "measures": []}, indent=2, ensure_ascii=False).removesuffix("[]\n}")
        measures = ",\n".join(f"    {json.dumps(measure, ensure_ascii=False)}" for measure in run["measures"])
        runs.append(textwrap.indent(f"{head}[\n{measures}\n  ]\n}}", "    "))
    return f"{lines}[\n{',\n'.join(runs)}\n  ]\n}}\n"


def latest(abaques):
    """The last measure of each scenario. Throughputs only compare on the machine of reference.

    A test of TLS has another load generator: its measures without TLS only serve to compare.
    """
    found = {}
    for run in abaques["runs"]:
        about_tls = any(measure["tls"] != "off" for measure in run["measures"])
        for measure in run["measures"]:
            if "rps" in measure and run["machine"] != abaques["reference_machine"]:
                continue
            if about_tls and measure["tls"] == "off":
                continue
            scenario = (measure["cpus"], *sorted(measure["plugins"]), measure["request"], measure["tls"])
            key = ("rps" in measure, scenario)
            found.pop(key, None)
            found[key] = {**measure, "version": run["version"], "date": run["date"]}
            if measure["tls"] != "off" and "rps" in measure:
                found[key]["rps_without_tls"] = _without_tls(run, measure)["rps"]
    return sorted(
        found.values(),
        key=lambda measure: (len(measure["plugins"]), measure["plugins"], measure["request"], measure["cpus"]),
    )


def _number(value, language):
    text = f"{value:,g}" if value < 1000 else f"{value:,.0f}"
    return text.replace(",", "\u202f").replace(".", ",") if language == "fr" else text


def _plugins(names, language):
    others = [name for name in names if name != "waf"]
    shown = [f"{len(others)} plugins"] if len(others) > 2 else [f"<code>{name}</code>" for name in others]
    return ", ".join(shown + ["<code>waf</code>"] * ("waf" in names)) or _NO_PLUGIN[language]


def _table(measures, language, *fields):
    index = ("en", "fr").index(language)
    plugins, cpus, version = _HEADS[language]
    rows = [(plugins, cpus, *(_COLUMNS[language][field] for field in fields), version)]
    for measure in measures:
        if fields[0] in measure and ("rps" in fields) == ("rps" in measure):
            details = filter(None, (_REQUESTS[measure["request"]][index], _TLS[measure["tls"]][index]))
            values = (_number(round(measure[field], 1), language) + _UNITS[language][field] for field in fields)
            case = f"{_plugins(measure['plugins'], language)} ({', '.join(details)})"
            rows.append((case, measure["cpus"], *values, measure["version"]))
    head, *body = (
        "<tr>" + "".join(f"<{tag}>{cell}</{tag}>" for cell in row) + "</tr>"
        for tag, row in zip(["th"] + ["td"] * (len(rows) - 1), rows, strict=True)
    )
    return f"<table><thead>{head}</thead><tbody>{''.join(body)}</tbody></table>"


def _plain(measures, language, tls):
    plain = {"cpus": 1, "plugins": [], "request": "GET", "tls": tls}
    measure = next(measure for measure in measures if "rps" in measure and plain.items() <= measure.items())
    return _number(measure["rps"], language)


def on_page_content(html, page, config, **kwargs):
    if not _MARKER.search(html):
        return html
    measures = latest(load())
    language = config.theme["language"]
    contents = {
        "json": lambda: json.dumps(measures, separators=(",", ":")).replace("<", "\\u003c"),
        "throughput": lambda: _table(measures, language, "rps", "p99_ms"),
        "memory": lambda: _table(measures, language, "memory_mb"),
        "reference": lambda: _plain(measures, language, "off"),
        "tls-keep-alive": lambda: _plain(measures, language, "keep-alive"),
        "tls-new-connection": lambda: _plain(measures, language, "new-connection"),
    }
    return _MARKER.sub(lambda match: contents[match[1]](), html)


def on_serve(server, config, builder, **kwargs):
    server.watch(str(PATH))
    return server
