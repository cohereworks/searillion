#!/usr/bin/env python3
"""Indexical-dependency tooling: declared versions, append-only ledger, generated findings.

Standard library only.

  python scripts/indexical.py plan --target declared|latest|both   # workflow matrix (JSON)
  python scripts/indexical.py append ROW.json [ROW.json ...]        # append rows to the ledger
  python scripts/indexical.py render                                # rebuild the generated section
  python scripts/indexical.py check                                 # CI: chain, sync, section current

The ledger (experiments/ledger/indexical.jsonl) is append-only. Each row
carries `seq` and `prev`, the SHA-256 of the previous line, so an edit or
a removal anywhere in the history breaks `check`.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DECLARED = ROOT / ".cohere" / "indexical.json"
LEDGER = ROOT / "experiments" / "ledger" / "indexical.jsonl"
FINDINGS = ROOT / "docs" / "FINDINGS.md"
WORKFLOWS = ROOT / ".github" / "workflows"
ROW_SCHEMA = "searillion/indexical-ledger@1"
BEGIN = "<!-- BEGIN GENERATED: indexical-ledger (python scripts/indexical.py render) -->"
END = "<!-- END GENERATED: indexical-ledger -->"
GENESIS = "genesis"


def declared() -> dict:
    return json.loads(DECLARED.read_text(encoding="utf-8"))


def ledger_lines() -> list[str]:
    if not LEDGER.is_file():
        return []
    return [line for line in LEDGER.read_text(encoding="utf-8").split("\n") if line]


def digest(line: str) -> str:
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def chain_problems(lines: list[str]) -> list[str]:
    problems, previous = [], GENESIS
    for index, line in enumerate(lines, start=1):
        try:
            row = json.loads(line)
        except json.JSONDecodeError as error:
            problems.append(f"ledger line {index}: not JSON ({error})")
            previous = digest(line)
            continue
        if row.get("schema") != ROW_SCHEMA:
            problems.append(f"ledger line {index}: schema is {row.get('schema')!r}")
        if row.get("seq") != index:
            problems.append(f"ledger line {index}: seq is {row.get('seq')!r}")
        if row.get("prev") != previous:
            problems.append(
                f"ledger line {index}: prev does not match the previous line; "
                "the ledger is append-only and an earlier row was changed"
            )
        if row.get("suite") != "full":
            problems.append(f"ledger line {index}: only full-suite rows belong here")
        previous = digest(line)
    return problems


def cmd_plan(argv: list[str]) -> int:
    target = argv[argv.index("--target") + 1] if "--target" in argv else "declared"
    if target not in ("declared", "latest", "both"):
        print("--target must be declared, latest, or both", file=sys.stderr)
        return 2
    current = declared()["current"]
    cells = []
    if target in ("declared", "both"):
        cells.append({"target": "declared", "python": current["python"],
                      "graphillion": f"graphillion=={current['graphillion']}"})
    if target in ("latest", "both"):
        cells.append({"target": "latest", "python": "3.x",
                      "graphillion": "graphillion"})
    print(json.dumps({"runner": current["runner"], "matrix": {"include": cells}}))
    return 0


def cmd_append(argv: list[str]) -> int:
    if not argv:
        print("append needs at least one row file", file=sys.stderr)
        return 2
    lines = ledger_lines()
    problems = chain_problems(lines)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    incoming = []
    for name in argv:
        row = json.loads(Path(name).read_text(encoding="utf-8"))
        if row.get("schema") != ROW_SCHEMA:
            print(f"{name}: not a {ROW_SCHEMA} row", file=sys.stderr)
            return 1
        if row.get("suite") != "full":
            print(f"{name}: smoke rows measure no frontier and are not recorded",
                  file=sys.stderr)
            return 1
        if "seq" in row or "prev" in row:
            print(f"{name}: row is already chained", file=sys.stderr)
            return 1
        incoming.append(row)
    incoming.sort(key=lambda r: (r["recorded_at"], r["environment"]["target"]))
    for row in incoming:
        row["seq"] = len(lines) + 1
        row["prev"] = digest(lines[-1]) if lines else GENESIS
        lines.append(json.dumps(row, sort_keys=True))
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"appended {len(incoming)} row(s); ledger now has {len(lines)}")
    return 0


def pair(entry: dict | None) -> str:
    if not entry:
        return "not run"
    done, bound = entry.get("largest_completed_n"), entry.get("smallest_bounded_n")
    return f"{'–' if done is None else done} → {'–' if bound is None else bound}"


def seconds(value) -> str:
    return "–" if value is None else f"{value:.3f}"


def probe(row: dict, probe_id: str) -> dict:
    for item in row["probes"]:
        if item["id"] == probe_id:
            return item
    return {}


def where(env: dict) -> str:
    if env["origin"] == "ci":
        label = env.get("runner_label") or "runner"
        return f"CI `{label}`, {env.get('cpu_model') or 'unknown CPU'}, {env.get('cpu_count')} cores"
    return f"local, {env.get('cpu_model') or 'unknown CPU'}, {env.get('cpu_count')} cores"


def evidence(env: dict) -> str:
    if env.get("run_id"):
        return (f"[run {env['run_id']}](https://github.com/cohereworks/searillion/"
                f"actions/runs/{env['run_id']})")
    return "local run"


def render_section() -> str:
    spec = declared()
    reference = spec["reference_frontiers"]
    current = spec["current"]
    rows = [json.loads(line) for line in ledger_lines()]
    series = list(reference)
    out = [BEGIN, ""]
    out.append(
        "This section is generated from "
        "[`experiments/ledger/indexical.jsonl`](../experiments/ledger/indexical.jsonl). "
        "Do not edit it by hand; run `python scripts/indexical.py render`. "
        "CI fails if it is out of date."
    )
    out.append("")
    out.append(
        f"**Declared current versions** ([`.cohere/indexical.json`](../.cohere/indexical.json)): "
        f"Python {current['python']}, Graphillion {current['graphillion']}, "
        f"runner `{current['runner']}`, JavaScript actions on {current['actions_node_runtime']}. "
        f"Time bound: {spec['limit_seconds']} s per probe, whole process."
    )
    out.append("")
    if not rows:
        out.append("The ledger is empty: no rerun has been recorded yet.")
        out.extend(["", END])
        return "\n".join(out)

    out.append("### Environments measured")
    out.append("")
    out.append("| Row | Recorded (UTC) | Version set | Python | Graphillion | Where | Evidence |")
    out.append("| ---: | --- | --- | --- | --- | --- | --- |")
    for row in rows:
        env = row["environment"]
        if row["status"] != "measured":
            out.append(f"| {row['seq']} | {row['recorded_at']} | {env['target']} | "
                       f"{env['python']} | {env['graphillion']} | {where(env)} | "
                       f"{evidence(env)}; **environment could not be built** |")
            continue
        out.append(f"| {row['seq']} | {row['recorded_at']} | {env['target']} | "
                   f"{env['python']} | {env['graphillion']} | {where(env)} | "
                   f"{evidence(env)} |")
    out.append("")

    out.append("### Frontier positions under the time bound")
    out.append("")
    out.append("Each cell is *largest n completed → smallest n that hit the bound* "
               "among the sizes probed. **Bold** marks a cell that differs from the "
               "recorded reference. One run per row: a single differing cell is an "
               "observation to repeat, not yet a moved frontier.")
    out.append("")
    out.append("| Row | " + " | ".join(series) + " |")
    out.append("| ---: | " + " | ".join("---" for _ in series) + " |")
    out.append("| recorded reference | " + " | ".join(
        f"{pair(reference[name])} ({reference[name]['source']})" for name in series
    ) + " |")
    for row in rows:
        if row["status"] != "measured":
            continue
        cells = []
        for name in series:
            got = row["frontier"].get(name)
            text = pair(got)
            same = got and all(got.get(key) == reference[name][key]
                               for key in ("largest_completed_n", "smallest_bounded_n"))
            cells.append(text if same else f"**{text}**")
        out.append(f"| {row['seq']} | " + " | ".join(cells) + " |")
    out.append("")

    out.append("### Structural checks and ratios")
    out.append("")
    out.append("| Row | Completed probes with exact oracle or closed-form count | "
               "Bijection node formula, n=5–8 | Greedy ÷ as-is build, n=10 | "
               "Bijections n=8 (s) | Functions n=8 (s) | Function build n=18 (s) | "
               "Functions n=9 (s) |")
    out.append("| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |")
    for row in rows:
        if row["status"] != "measured":
            continue
        completed = [p for p in row["probes"] if p["classification"] == "completed"]
        verified = [p for p in completed
                    if p.get("exact_family_oracle") or p.get("count_matches_closed_form")]
        traces = [p for p in row["probes"] if p["series"] == "bijection-row-nodes"]
        matched = [p for p in traces if p.get("binomial_formula_matches")
                   and p["classification"] == "completed"]
        greedy = probe(row, "function-order-greedy-n10").get("build_wall_seconds")
        as_is = probe(row, "function-order-as-is-n10").get("build_wall_seconds")
        ratio = f"{greedy / as_is:.0f}×" if greedy and as_is else "–"
        out.append(
            f"| {row['seq']} | {len(verified)} of {len(completed)} | "
            f"{len(matched)} of {len(traces)} traces match | {ratio} | "
            f"{seconds(probe(row, 'compose-bijections-n8').get('constraint_wall_seconds'))} | "
            f"{seconds(probe(row, 'compose-functions-n8').get('constraint_wall_seconds'))} | "
            f"{seconds(probe(row, 'function-build-n18').get('build_wall_seconds'))} | "
            f"{seconds(probe(row, 'compose-functions-n9').get('constraint_wall_seconds'))} |"
        )
    out.append("")
    out.append("Composition times are constraint construction only (factor builds and "
               "final projection excluded), as in R13–R17. A dash means the probe hit "
               "the bound before that phase finished.")
    out.append("")

    latest = [row for row in rows if row["environment"]["target"] == "latest"]
    out.append("### Drift against the declared versions")
    out.append("")
    if not latest:
        out.append("No `latest` row has been recorded yet, so drift between the declared "
                   "versions and the newest available Python and Graphillion is "
                   "**not measured**. The scheduled workflow records it.")
    else:
        env = latest[-1]["environment"]
        python_drift = not env["python"].startswith(current["python"] + ".")
        graphillion_drift = env["graphillion"] != current["graphillion"]
        out.append(
            f"Newest `latest` row (row {latest[-1]['seq']}, {latest[-1]['recorded_at']}): "
            f"Python {env['python']}, Graphillion {env['graphillion']}. "
            + ("Python is ahead of the declared version. " if python_drift
               else "Python matches the declared version. ")
            + ("Graphillion differs from the declared version." if graphillion_drift
               else "Graphillion matches the declared version.")
        )
    out.extend(["", END])
    return "\n".join(out)


def splice(text: str, section: str) -> str:
    pattern = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.S)
    if not pattern.search(text):
        raise SystemExit(f"{FINDINGS.relative_to(ROOT)} has no generated-section markers")
    return pattern.sub(lambda _match: section, text, count=1)


def cmd_render(_argv: list[str]) -> int:
    text = FINDINGS.read_text(encoding="utf-8")
    FINDINGS.write_text(splice(text, render_section()), encoding="utf-8")
    print(f"rendered {FINDINGS.relative_to(ROOT)} from {len(ledger_lines())} ledger row(s)")
    return 0


def sync_problems() -> list[str]:
    """The declared versions must be the ones the workflows actually use."""
    spec = declared()
    current, baselines = spec["current"], spec["baselines"]
    problems = []
    phase0 = (WORKFLOWS / "phase0.yml").read_text(encoding="utf-8")
    for key in ("python", "graphillion"):
        match = re.search(rf"^\s*{key}: \[(.*?)\]\s*$", phase0, re.M)
        listed = re.findall(r'"([^"]+)"', match.group(1)) if match else []
        wanted = [current[key], *baselines[key]]
        if sorted(listed) != sorted(wanted):
            problems.append(
                f"phase0.yml {key} matrix {listed} does not equal declared "
                f"current + baselines {wanted}"
            )
    for path in sorted(WORKFLOWS.glob("*.yml")):
        for action, version in re.findall(r"uses:\s*([\w./-]+)@([\w.-]+)",
                                          path.read_text(encoding="utf-8")):
            want = current["actions"].get(action)
            if want is None:
                problems.append(f"{path.name}: action {action} is not declared")
            elif version != want:
                problems.append(f"{path.name}: {action}@{version}, declared {want}")
    return problems


def cmd_check(_argv: list[str]) -> int:
    problems = chain_problems(ledger_lines()) + sync_problems()
    text = FINDINGS.read_text(encoding="utf-8")
    if splice(text, render_section()) != text:
        problems.append("docs/FINDINGS.md generated section is out of date; "
                        "run python scripts/indexical.py render")
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        return 1
    print(f"indexical: ledger chain intact ({len(ledger_lines())} rows), "
          "declared versions in sync with workflows, generated section current")
    return 0


COMMANDS = {"plan": cmd_plan, "append": cmd_append, "render": cmd_render,
            "check": cmd_check}


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in COMMANDS:
        print(__doc__, file=sys.stderr)
        return 2
    return COMMANDS[argv[0]](argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
