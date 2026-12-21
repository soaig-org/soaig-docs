"""Writes the coverage of the unit tests in the format of the badges of shields.io.

Usage: coverage_badge.py <report of coverage.py, in JSON> <badge to write>

The badge is a file of the site: the workflow needs no right to write in the repository.
"""

import json
import sys
from pathlib import Path

report, badge = map(Path, sys.argv[1:])
percent = json.loads(report.read_text(encoding="utf-8"))["totals"]["percent_covered_display"]
badge.parent.mkdir(exist_ok=True)
badge.write_text(
    json.dumps({"schemaVersion": 1, "label": "coverage", "message": f"{percent}%", "color": "brightgreen"}),
    encoding="utf-8",
)
