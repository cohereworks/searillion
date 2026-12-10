#!/usr/bin/env bash
# Every technical gate for a release candidate, in one place.
# Ordinary CI (phase0) and the release workflow both run exactly this.
# The owner-decision gate (scripts/license_gate.py without --warn) is
# deliberately NOT here: it runs last and alone in the release workflow.
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== unit, oracle, lab-book, demo, and release-consistency tests"
python -m pytest -q

echo "== demo storyboard replay and artifact freshness"
python demo/run.py --check

echo "== indexical ledger chain, declared-version sync, generated findings"
python scripts/indexical.py check

echo "== owner decisions (reported, not enforced here)"
python scripts/license_gate.py --warn
