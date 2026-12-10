#!/usr/bin/env python3
"""Indexical rerun suite: re-measure the recorded frontiers on *this* environment.

The R-series frontiers were measured on one Graphillion version, one Python
version, and one class of runner. This suite replays a fixed, bounded set of
those probes through the unmodified experiment runners and writes ONE ledger
row describing the environment and every probe outcome. It never edits
recorded evidence; `scripts/indexical.py append` adds the row to
experiments/ledger/indexical.jsonl.

    python experiments/indexical_suite.py --output row.json
    python experiments/indexical_suite.py --smoke --output row.json   # tiny sizes, for tests

Every probe runs in its own process under the declared time bound (the same
`timeout 30s` rule the R-series used). A timeout is a classified boundary
observation, not a failure and not a result.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import platform
import subprocess
import sys
import tempfile
from importlib import metadata
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DECLARED = ROOT / ".cohere" / "indexical.json"
ROW_SCHEMA = "searillion/indexical-ledger@1"

# (series, probe id, runner, arguments). Sizes bracket each recorded frontier.
FULL = [
    ("function-order", "function-order-as-is-n10", "function_ordering.py",
     ["--n", "10", "--traversal", "as-is", "--pair-order", "row-major"]),
    ("function-order", "function-order-greedy-n10", "function_ordering.py",
     ["--n", "10", "--traversal", "greedy", "--pair-order", "row-major"]),
    *[("function-build", f"function-build-n{n}", "function_ordering.py",
       ["--n", str(n), "--traversal", "as-is", "--pair-order", "row-major"])
      for n in (16, 18, 19)],
    *[("compose-functions", f"compose-functions-n{n}", "composition_graft.py",
       ["--n", str(n), "--algorithm", "row-graft", "--family", "total-functions"])
      for n in (8, 9, 10)],
    *[("compose-bijections", f"compose-bijections-n{n}", "composition_graft.py",
       ["--n", str(n), "--algorithm", "row-graft", "--family", "bijections"])
      for n in (8, 9)],
    *[("compose-unrestricted", f"compose-unrestricted-n{n}", "composition_graft.py",
       ["--n", str(n), "--algorithm", "row-graft", "--family", "unrestricted"])
      for n in (4, 5)],
    *[("compose-functions-delayed-graft", f"compose-functions-delayed-graft-n{n}",
       "composition_graft.py",
       ["--n", str(n), "--algorithm", "graft", "--family", "total-functions"])
      for n in (5, 6)],
    ("compose-single-edge", "compose-single-edge-n12", "composition_graft.py",
     ["--n", "12", "--algorithm", "row-graft", "--family", "single-edge"]),
    *[("bijection-row-nodes", f"bijection-row-nodes-n{n}", "composition_graft.py",
       ["--n", str(n), "--algorithm", "row-graft", "--family", "bijections",
        "--zdd-nodes"])
      for n in (5, 6, 7, 8)],
]

SMOKE = [
    ("function-build", "function-build-n4", "function_ordering.py",
     ["--n", "4", "--traversal", "as-is", "--pair-order", "row-major"]),
    ("compose-functions", "compose-functions-n3", "composition_graft.py",
     ["--n", "3", "--algorithm", "row-graft", "--family", "total-functions"]),
    ("bijection-row-nodes", "bijection-row-nodes-n3", "composition_graft.py",
     ["--n", "3", "--algorithm", "row-graft", "--family", "bijections", "--zdd-nodes"]),
]


def arg_value(args: list[str], flag: str) -> str | None:
    return args[args.index(flag) + 1] if flag in args else None


def read_rows(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            pass  # a process killed mid-write may leave one partial line
    return rows


def run_probe(series: str, probe_id: str, runner: str, args: list[str],
              limit: float, scratch: Path) -> dict:
    output = scratch / f"{probe_id}.jsonl"
    command = [sys.executable, str(ROOT / "experiments" / runner), *args,
               "--output", str(output)]
    n = int(arg_value(args, "--n"))
    probe = {
        "id": probe_id, "series": series, "runner": f"experiments/{runner}",
        "args": args, "n": n,
    }
    try:
        done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                              timeout=limit)
        probe["classification"] = "completed" if done.returncode == 0 else "error"
        if done.returncode != 0:
            probe["error_tail"] = done.stderr.strip().splitlines()[-3:]
    except subprocess.TimeoutExpired:
        probe["classification"] = "resource_bound"
        probe["reason"] = "timeout"
    rows = read_rows(output)
    by_name = {row["name"]: row for row in rows}
    if rows:
        probe["peak_rss_kib"] = max(row["peak_rss_kib"] for row in rows)
    checkpoints = [row for row in rows
                   if row["name"] == "finish_target_row_and_eliminate_r_row"]
    if runner == "composition_graft.py":
        if arg_value(args, "--algorithm") == "row-graft":
            probe["last_completed_row"] = len(checkpoints)
        nodes = [row["metadata"]["zdd_nodes"] for row in checkpoints]
        if "--zdd-nodes" in args:
            probe["row_boundary_nodes"] = nodes
            probe["node_method"] = "setset.dumps nonterminal lines"
            if arg_value(args, "--family") == "bijections":
                formula = [n * 2 ** (n - 1) * (comb(n, k) + 1)
                           for k in range(1, len(nodes) + 1)]
                probe["binomial_formula_matches"] = nodes == formula
        for key, name in (
            ("constraint_wall_seconds", "build_composition_constraint_family"),
            ("projection_wall_seconds", "project_composition_to_target"),
        ):
            if name in by_name:
                probe[key] = by_name[name]["wall_seconds"]
        if "count_composed_family" in by_name:
            probe["target_count"] = by_name["count_composed_family"]["result"]
        oracle = [row for row in rows if row["name"].startswith("verify_against_")]
        if oracle:
            probe["exact_family_oracle"] = oracle[0]["result"] is True
    else:
        row = by_name.get("build_function_family")
        if row:
            probe["build_wall_seconds"] = row["wall_seconds"]
            probe["family_count"] = row["result"]
            probe["count_matches_closed_form"] = (
                row["result"] == row["metadata"]["expected"]
            )
    return probe


def frontier(probes: list[dict]) -> dict:
    result: dict[str, dict] = {}
    for probe in probes:
        entry = result.setdefault(
            probe["series"], {"largest_completed_n": None, "smallest_bounded_n": None}
        )
        n = probe["n"]
        if probe["classification"] == "completed":
            if entry["largest_completed_n"] is None or n > entry["largest_completed_n"]:
                entry["largest_completed_n"] = n
        elif probe["classification"] == "resource_bound":
            if entry["smallest_bounded_n"] is None or n < entry["smallest_bounded_n"]:
                entry["smallest_bounded_n"] = n
    return result


def cpu_model() -> str | None:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or None


def mem_total_kib() -> int | None:
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):
                return int(line.split()[1])
    except OSError:
        pass
    return None


def git_commit() -> str | None:
    if os.environ.get("GITHUB_SHA"):
        return os.environ["GITHUB_SHA"]
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
                              capture_output=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def graphillion_version() -> str:
    try:
        return metadata.version("graphillion")
    except metadata.PackageNotFoundError:
        return "uninstalled"


def environment(target: str) -> dict:
    env = os.environ
    in_actions = env.get("GITHUB_ACTIONS") == "true"
    return {
        "origin": "ci" if in_actions else "local",
        "target": target,
        "python": sys.version.split()[0],
        "graphillion": graphillion_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_model": cpu_model(),
        "cpu_count": os.cpu_count(),
        "mem_total_kib": mem_total_kib(),
        "runner_label": env.get("INDEXICAL_RUNNER_LABEL"),
        "runner_name": env.get("RUNNER_NAME"),
        "runner_image": (f"{env.get('ImageOS')}/{env.get('ImageVersion')}"
                         if env.get("ImageOS") else None),
        "run_id": int(env["GITHUB_RUN_ID"]) if env.get("GITHUB_RUN_ID") else None,
        "run_attempt": (int(env["GITHUB_RUN_ATTEMPT"])
                        if env.get("GITHUB_RUN_ATTEMPT") else None),
        "workflow": env.get("GITHUB_WORKFLOW"),
        "event": env.get("GITHUB_EVENT_NAME"),
        "ref": env.get("GITHUB_REF_NAME"),
        "commit": git_commit(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", required=True)
    parser.add_argument("--target", choices=("declared", "latest", "local"),
                        default="local",
                        help="which version set this environment was built from")
    parser.add_argument("--smoke", action="store_true",
                        help="tiny sizes: checks the machinery, measures no frontier")
    parser.add_argument("--install-failed", action="store_true",
                        help="record that this environment could not be built")
    args = parser.parse_args()

    declared = json.loads(DECLARED.read_text(encoding="utf-8"))
    limit = declared["limit_seconds"]
    probes: list[dict] = []
    status = "install_failed" if args.install_failed else "measured"
    if not args.install_failed:
        with tempfile.TemporaryDirectory() as scratch:
            for series, probe_id, runner, probe_args in (SMOKE if args.smoke else FULL):
                print(f"probe {probe_id} ...", flush=True)
                probe = run_probe(series, probe_id, runner, probe_args, limit,
                                  Path(scratch))
                print(f"  {probe['classification']}", flush=True)
                probes.append(probe)

    row = {
        "schema": ROW_SCHEMA,
        "recorded_at": datetime.datetime.now(datetime.timezone.utc)
        .strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": status,
        "suite": "smoke" if args.smoke else "full",
        "limit_seconds": limit,
        "declared_current": declared["current"],
        "environment": environment(args.target),
        "frontier": frontier(probes),
        "probes": probes,
    }
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(row, sort_keys=True) + "\n", encoding="utf-8")
    errors = [p["id"] for p in probes if p["classification"] == "error"]
    if errors:
        print("probes failed (not a resource bound): " + ", ".join(errors),
              file=sys.stderr)
        return 1
    print(f"wrote {out} ({len(probes)} probes, status {status})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
