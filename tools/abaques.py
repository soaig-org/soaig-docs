#!/usr/bin/env python3
"""Adds a performance test to data/abaques.json, which feeds the calculator of docs/sizing.md.

The scripts of bench/ in soaig-core print one line per result: `MEASURE {"cpus": 1, ...}`. The
fields are the ones that hooks/abaques.py checks. The rest of their output is ignored.

  bench/run.sh 20 3 | tee result.txt
  tools/abaques.py --version 0.4.0 --commit 897628a --machine "Mac mini, Apple M5 Pro" --arch arm64 < result.txt
"""

import argparse
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "hooks"))

import abaques


def _measures(lines):
    prefix = "MEASURE "
    return [json.loads(line.removeprefix(prefix)) for line in lines if line.startswith(prefix)]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("version", "commit", "machine", "arch"):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--date", default=datetime.date.today().isoformat())
    parser.add_argument("--file", type=pathlib.Path, default=abaques.PATH)
    options = parser.parse_args()

    measures = _measures(sys.stdin)
    if not measures:
        sys.exit("No line starts with MEASURE")
    content = json.loads(options.file.read_text(encoding="utf-8"))
    run = {name: getattr(options, name) for name in ("version", "commit", "date", "machine", "arch")}
    content["runs"].append({**run, "measures": measures})
    try:
        abaques.check(content)
    except ValueError as error:
        sys.exit(str(error))
    options.file.write_text(abaques.dump(content), encoding="utf-8")
    print(f"{len(measures)} measures added to {options.file}")


if __name__ == "__main__":
    main()
