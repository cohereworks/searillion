"""Release-candidate consistency: version, delivery gate, closed bounds, write-up."""

import json
import re
import subprocess
import sys
from pathlib import Path

import searillion

ROOT = Path(__file__).resolve().parents[1]
RELEASE = json.loads((ROOT / ".cohere" / "release.json").read_text(encoding="utf-8"))


def read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def test_candidate_version_is_the_same_everywhere():
    candidate = RELEASE["candidate"]
    pep440 = candidate.replace("-rc.", "rc")
    assert f'version = "{pep440}"' in read("pyproject.toml")
    assert searillion.__version__ == pep440
    assert f"## {candidate}" in read("CHANGELOG.md")
    assert candidate in read("RELEASE.md")


def test_classification_is_recorded_with_its_justification():
    assert RELEASE["classification"] in ("experiment", "product", "experiment-with-product")
    release = read("RELEASE.md")
    assert f"**{RELEASE['classification']}**" in release
    assert "## Stop condition" in release
    assert "## Owner decisions" in release


def test_delivery_gate_blocks_exactly_while_owner_decisions_are_open():
    gate = [sys.executable, str(ROOT / "scripts" / "license_gate.py")]
    strict = subprocess.run(gate, capture_output=True, text=True)
    warn = subprocess.run([*gate, "--warn"], capture_output=True, text=True)
    undecided = (RELEASE["delivery"] not in ("public", "private")
                 or RELEASE["license"]["status"] != "decided")
    assert warn.returncode == 0
    assert strict.returncode == (1 if undecided else 0)
    if undecided:
        assert "DELIVERY BLOCKED" in strict.stdout
        assert not (ROOT / "LICENSE").exists(), (
            "a LICENSE file exists but .cohere/release.json says undecided"
        )
        assert "No license has been selected yet." in read("README.md")


def test_work_plan_has_no_open_boxes_and_every_residue_reference_resolves():
    plan = read("WORKPLAN.md")
    assert "[ ]" not in plan, "every plan item is finished or moved to Open residue"
    assert "## Open residue" in plan
    residue = plan.split("## Open residue", 1)[1]
    defined = set(re.findall(r"^### (OR-\d+)", residue, re.M))
    referenced = set(re.findall(r"OR-\d+", plan))
    assert defined and referenced == defined, (
        f"undefined: {sorted(referenced - defined)}, unused: {sorted(defined - referenced)}"
    )
    for block in re.split(r"^### OR-\d+", residue, flags=re.M)[1:]:
        assert "**Unresolved:**" in block and "**Next experiment:**" in block


def test_findings_write_up_exists_and_is_linked():
    findings = read("docs/FINDINGS.md")
    for heading in ("## Research question", "## Method", "## Findings",
                    "## Negative and adverse results", "## Limits",
                    "## Indexical ledger (generated)"):
        assert heading in findings, f"docs/FINDINGS.md is missing {heading}"
    assert "(docs/FINDINGS.md)" in read("README.md")
    assert "docs/FINDINGS.md" in read("LABBOOK.md")
