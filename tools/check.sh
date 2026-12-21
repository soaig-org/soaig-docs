#!/bin/sh
# Every check of the site: the same ones run before a push (lefthook.yml) and in CI.
#
# Usage: tools/check.sh [base revision]
set -eu
cd "$(dirname "$0")/.."

tools/check-translations.sh "$@"
uv run mkdocs build --strict
uv run pytest --quiet --cov --cov-report=term --cov-report=json
uv run python tools/coverage_badge.py .cache/coverage.json site/badges/coverage.json
