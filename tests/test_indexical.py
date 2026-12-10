"""Guards for the indexical-dependency drop-in path (rc1 contract, section 2d)."""

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"


def load_tool():
    spec = importlib.util.spec_from_file_location(
        "indexical_tool", ROOT / "scripts" / "indexical.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


TOOL = load_tool()


def test_declared_versions_file_is_complete():
    spec = TOOL.declared()
    assert spec["schema"] == "searillion/indexical@1"
    for key in ("python", "graphillion", "runner", "actions_node_runtime", "actions"):
        assert spec["current"][key]
    assert spec["limit_seconds"] == 30
    for name, reference in spec["reference_frontiers"].items():
        assert reference["largest_completed_n"] < reference["smallest_bounded_n"], name
        assert reference["source"].startswith("R")


def test_ledger_chain_declared_sync_and_generated_section_are_current():
    assert TOOL.chain_problems(TOOL.ledger_lines()) == []
    assert TOOL.sync_problems() == []
    text = TOOL.FINDINGS.read_text(encoding="utf-8")
    assert TOOL.splice(text, TOOL.render_section()) == text, (
        "docs/FINDINGS.md generated section is stale; "
        "run python scripts/indexical.py render"
    )


def test_ledger_has_recorded_rows_and_each_names_its_environment():
    rows = [json.loads(line) for line in TOOL.ledger_lines()]
    assert rows, "the ledger must hold at least one measured row"
    for row in rows:
        env = row["environment"]
        for key in ("origin", "target", "python", "graphillion", "platform", "commit"):
            assert env[key], f"row {row['seq']} does not record {key}"
        if env["origin"] == "ci":
            assert env["run_id"], f"row {row['seq']} is a CI row without a run id"


def chained(rows):
    lines = []
    for index, row in enumerate(rows, start=1):
        row = dict(row, seq=index,
                   prev=TOOL.digest(lines[-1]) if lines else TOOL.GENESIS)
        lines.append(json.dumps(row, sort_keys=True))
    return lines


def test_chain_detects_edits_removals_and_reordering():
    base = {"schema": TOOL.ROW_SCHEMA, "suite": "full"}
    lines = chained([dict(base, value=i) for i in range(3)])
    assert TOOL.chain_problems(lines) == []

    edited = list(lines)
    edited[0] = edited[0].replace('"value": 0', '"value": 9')
    assert any("append-only" in p for p in TOOL.chain_problems(edited))
    assert TOOL.chain_problems(lines[1:]) != []
    assert TOOL.chain_problems([lines[1], lines[0], lines[2]]) != []


def test_suite_smoke_run_produces_a_valid_row_that_append_refuses(tmp_path, monkeypatch):
    """The rerun machinery works here; smoke rows can never enter the ledger."""
    out = tmp_path / "row.json"
    subprocess.run(
        [sys.executable, str(ROOT / "experiments" / "indexical_suite.py"),
         "--smoke", "--output", str(out)],
        cwd=ROOT, check=True, capture_output=True, text=True, timeout=120,
    )
    row = json.loads(out.read_text(encoding="utf-8"))
    assert row["schema"] == TOOL.ROW_SCHEMA and row["suite"] == "smoke"
    assert [p["classification"] for p in row["probes"]] == ["completed"] * 3
    assert row["probes"][0]["count_matches_closed_form"] is True
    assert row["probes"][1]["exact_family_oracle"] is True
    assert row["probes"][2]["binomial_formula_matches"] is True
    assert row["probes"][2]["row_boundary_nodes"] == [48, 48, 24]
    assert row["environment"]["python"] == sys.version.split()[0]

    ledger = tmp_path / "ledger.jsonl"
    monkeypatch.setattr(TOOL, "LEDGER", ledger)
    assert TOOL.cmd_append([str(out)]) == 1
    assert not ledger.exists()

    row["suite"] = "full"
    out.write_text(json.dumps(row), encoding="utf-8")
    assert TOOL.cmd_append([str(out)]) == 0
    assert TOOL.cmd_append([str(out)]) == 0
    lines = TOOL.ledger_lines()
    assert len(lines) == 2 and TOOL.chain_problems(lines) == []
    assert json.loads(lines[1])["prev"] == TOOL.digest(lines[0])
    section = TOOL.render_section()
    assert section.startswith(TOOL.BEGIN) and section.endswith(TOOL.END)
    assert "| 2 |" in section


def test_install_failure_is_recorded_as_a_row_not_dropped(tmp_path):
    out = tmp_path / "row.json"
    subprocess.run(
        [sys.executable, str(ROOT / "experiments" / "indexical_suite.py"),
         "--install-failed", "--target", "latest", "--output", str(out)],
        cwd=ROOT, check=True, capture_output=True, text=True, timeout=60,
    )
    row = json.loads(out.read_text(encoding="utf-8"))
    assert row["status"] == "install_failed" and row["probes"] == []
    assert row["environment"]["target"] == "latest"


def test_plan_reads_the_declared_versions():
    current = TOOL.declared()["current"]
    done = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "indexical.py"), "plan",
         "--target", "both"],
        check=True, capture_output=True, text=True,
    )
    plan = json.loads(done.stdout)
    assert plan["runner"] == current["runner"]
    declared, latest = plan["matrix"]["include"]
    assert declared == {"target": "declared", "python": current["python"],
                        "graphillion": f"graphillion=={current['graphillion']}"}
    assert latest["target"] == "latest" and latest["graphillion"] == "graphillion"


def test_rerun_workflow_is_scheduled_dispatchable_and_reads_the_plan():
    text = (WORKFLOWS / "indexical-rerun.yml").read_text(encoding="utf-8")
    assert "schedule:" in text and "workflow_dispatch:" in text
    assert "scripts/indexical.py plan" in text
    assert "fromJSON(needs.plan.outputs.matrix)" in text
    assert "scripts/indexical.py append" in text


@pytest.mark.parametrize("path", sorted(WORKFLOWS.glob("*.yml")), ids=lambda p: p.name)
def test_no_workflow_gives_untrusted_pull_requests_write_access(path):
    """Public repository: pull-request workflows stay read-only."""
    text = path.read_text(encoding="utf-8")
    assert "pull_request_target" not in text
    assert re.search(r"^permissions:\n  contents: read\n", text, re.M), (
        f"{path.name} must default to read-only permissions"
    )
    if re.search(r":\s*write\b", text):
        assert not re.search(r"^\s*pull_request:", text, re.M), (
            f"{path.name} grants a write permission and runs on pull requests"
        )
