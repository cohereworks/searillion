# Changelog

All notable changes to this project are recorded here. Versions follow
[Semantic Versioning](https://semver.org/); the Python package uses the
equivalent PEP 440 spelling (`0.1.0rc1`).

## 0.1.0-rc.1 — 2026-12-10

First release candidate. It closes the first round of experiments
(R1–R17, L001, L002) and defines the candidate V1 surface of the engine.
No engine behavior changed in this candidate: `src/searillion/` differs
from the previous commit on `main` only in its version string.

### Added

- **Consolidated findings**: `docs/FINDINGS.md` with the research
  question, method, eight headline findings with evidence levels, negative
  and adverse results, and limits.
- **Demo of the full feature set**: `demo/storyboard.json`
  (`cohere/demo-storyboard@1`, 14 scenes), deterministic scene script
  `demo/scenes.py`, and runner `demo/run.py`, which replays every scene,
  checks its expected output, and writes a narrated transcript, an
  asciicast, and a captioned SVG animation to `demo/out/`.
- **Demo regression gate**: `tests/test_demo.py` replays every scene,
  requires every scene to name existing defending tests that the CI gate
  collects, checks the committed demo artifacts are current, checks the
  README feature list names the same scenes, and checks every public
  method and property appears in a scene.
- **Defending tests** for demonstrated behavior that had none
  (`tests/test_feature_set.py`): family difference and truthiness, empty
  families, closed-form counts at 10^10 and 16!, a 12^24 joint count,
  agreement of all three composition constructors, n=6 family-equality
  oracles, and JSONL serialization of measurement rows.
- **Indexical-dependency path**: `.cohere/indexical.json` declares the
  current Python, Graphillion, runner, and action versions in one place;
  `experiments/indexical_suite.py` re-measures the recorded frontiers
  through the unmodified R-series runners; `scripts/indexical.py` appends
  rows to the hash-chained ledger `experiments/ledger/indexical.jsonl`
  and regenerates a section of `docs/FINDINGS.md`; the
  `indexical-rerun` workflow runs monthly, on dispatch, and when the
  declared file changes.
- **L002** lab-book entry: preregistered re-measurement of the recorded
  frontiers on changed environments, with the first three ledger rows
  (one local, two CI: declared versions and newest Python).
- **Release gating**: `scripts/gates.sh` (every technical gate),
  `scripts/license_gate.py` and `.cohere/release.json` (owner decisions),
  `.github/workflows/release.yml` (technical gates, then the
  owner-decision gate), `RELEASE.md`, and this changelog.
- `tests/test_indexical.py` and `tests/test_release.py`: ledger chain,
  declared-version sync with the workflows, generated-section freshness,
  read-only permissions for every pull-request workflow, version
  consistency, and closed work-plan bounds.

### Changed

- Version `0.0.0` → `0.1.0rc1`.
- `WORKPLAN.md`: the round's boundary is closed. Every previously
  unchecked item is either done or moved to an **Open residue** entry
  (OR-1 to OR-11) that states what is unresolved and the next experiment.
- `README.md`: the headline now describes what is implemented (families
  of finite binary relations); the implemented feature set is listed
  scene by scene; equivalences, logical forms, and paths are described as
  directions, not capabilities; the License section states the consequence
  of the open decision.
- `phase0` workflow: also runs on pushes to `claude/**` branches, and its
  test step now runs `scripts/gates.sh` (tests, demo check, indexical
  check, owner-decision warning).
- `LABBOOK.md`: register entry for L002 and a link to the findings.

### Not changed

- `RESEARCH.md`, `labbook/L001-bijection-composition.md`,
  `labbook/AUDIT-2026-11-04.md`, `experiments/results/*.jsonl`, and the
  existing experiment runners are untouched. Recorded evidence is added
  to, never edited.

### Known open items

- License and delivery channel are undecided; the release workflow's
  final gate fails until the owner records both.
- [Issue #19](https://github.com/cohereworks/searillion/issues/19)
  (Asana "M1" provenance) remains open as residue OR-4.
