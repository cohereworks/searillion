# Release status: 0.1.0-rc.1

Candidate `0.1.0-rc.1` (Python package version `0.1.0rc1`), prepared
2026-12-10 on branch `claude/modest-turing-0ksd5f` under the COHERE rc1
contract. Machine-readable state: [`.cohere/release.json`](.cohere/release.json).

## Classification

**experiment-with-product**

Searillion is an experiment (when does a ZDD-backed family of finite
relations beat enumeration, and where does it stop?) whose results point
at one product with a definable V1: the exact relation-family engine the
experiments were run on. The work plan already names "an executable
finite-SEAR engine" and "a reusable ZDD-backed family algebra" as
possible exit products; the round's evidence (exact oracles on every
operation, a measured frontier for each expensive one) is what makes a
V1 scope definable.

### Product V1 scope

A Python library, `searillion`, for exact computation over families of
finite binary relations, backed by Graphillion. V1 is exactly the 14
scenes of [`demo/storyboard.json`](demo/storyboard.json):

- finite carriers; relation universes over A×B;
- families: all relations, exact cardinality, explicit, empty, total
  functions, bijections;
- family algebra: include, exclude, union, intersection, difference;
- exact counting without enumeration, and member enumeration for small
  families;
- a shared workspace for several typed relation signatures, with an
  optional explicit atom order;
- joint families (products), existential projection, and exact
  relational composition, with row elimination as the default composer;
- refusal instead of wrong answers: stale-universe guard, carrier
  identity for composition, disjoint signatures for products;
- a measurement helper that records timings, memory, and versions as
  JSONL.

Not in V1, and not claimed: any performance guarantee beyond the measured
frontiers; stability of underscore-prefixed constructors; more than one
active workspace per process; backends other than Graphillion;
equivalence relations and quotients; logical encodings; application
probes. A second, smaller product is implied but not scoped: the frontier
ledger as a benchmark corpus for decision-diagram engines.

### Assumptions made

1. The first users are researchers and engineers exploring combinatorial
   families from Python, who want exact answers and explicit errors more
   than speed.
2. One active workspace per process is acceptable for V1, because
   Graphillion's universe is process-global.
3. Graphillion stays the only backend for V1; Graphillion 2.1 on
   Python 3.12 is "current", with 1.10 and 1.11.post1 on Python 3.11 as
   compatibility baselines (the existing CI matrix).
4. POSIX only: the measurement helper uses the `resource` module.
5. The public names exported by `searillion/__init__.py` are the
   candidate V1 API. Nothing was renamed or removed for this candidate.

## What rc1 required and where it is

| Contract item | Where |
| --- | --- |
| 2a Demo storyboard, runner, animation | [`demo/storyboard.json`](demo/storyboard.json), [`demo/run.py`](demo/run.py), [`demo/out/`](demo/out/) (transcript, asciicast, captioned SVG animation) |
| 2a Regression test in ordinary CI | [`tests/test_demo.py`](tests/test_demo.py), run by `scripts/gates.sh` in the `phase0` workflow |
| 2a README claims agree with storyboard | README "Implemented feature set"; enforced by `test_readme_feature_list_and_storyboard_name_the_same_scenes` |
| 2b Research write-up | [`docs/FINDINGS.md`](docs/FINDINGS.md), linked from the README and the lab book |
| 2c Closed bounds, explicit residue | [`WORKPLAN.md`](WORKPLAN.md): no unchecked box; [Open residue](WORKPLAN.md#open-residue) OR-1 to OR-11 |
| 2d Indexical dependencies | [`.cohere/indexical.json`](.cohere/indexical.json), [`indexical-rerun.yml`](.github/workflows/indexical-rerun.yml), [`experiments/ledger/indexical.jsonl`](experiments/ledger/indexical.jsonl), generated section of the findings, `scripts/indexical.py check` in CI |
| 2e License and delivery gate | [`scripts/license_gate.py`](scripts/license_gate.py), [`.cohere/release.json`](.cohere/release.json), [`release.yml`](.github/workflows/release.yml); `--warn` in ordinary CI |

## Gates

Run all technical gates locally (inside the virtual environment):

```bash
bash scripts/gates.sh          # tests, demo replay, indexical check, owner-decision warning
python scripts/license_gate.py # owner decisions; exits 1 until they are recorded
```

Local results on the development container (Python 3.10.20,
Graphillion 2.1), 2026-12-10: `bash scripts/gates.sh` passed (137 tests;
14 demo scenes replayed with artifacts current; ledger chain, version
sync, and generated section current); `python scripts/license_gate.py`
exited 1 with "DELIVERY BLOCKED: OWNER DECISION REQUIRED", as required
while the decisions are open.

### CI evidence

On commit `07f5284` of this branch. The commits after it change
documentation only (`RELEASE.md`, one row of the `LABBOOK.md` register,
and one addendum in L002); phase0 was confirmed green on the branch head
as well, as stated in the hand-off report:

| Workflow | Trigger | Run | Conclusion |
| --- | --- | --- | --- |
| phase0 (`scripts/gates.sh` on Python 3.11 and 3.12 × Graphillion 1.10, 1.11.post1, 2.1) | push | [48652328127](https://github.com/cohereworks/searillion/actions/runs/48652328127) | success, 6 of 6 cells |
| phase1-relations | dispatch | [48652360284](https://github.com/cohereworks/searillion/actions/runs/48652360284) | success |
| structured-relations | dispatch | [48652368383](https://github.com/cohereworks/searillion/actions/runs/48652368383) | success |
| function-ordering | dispatch | [48652352900](https://github.com/cohereworks/searillion/actions/runs/48652352900) | success |
| function-frontier | dispatch | [48652348262](https://github.com/cohereworks/searillion/actions/runs/48652348262) | success |
| joint-functions | dispatch | [48652356837](https://github.com/cohereworks/searillion/actions/runs/48652356837) | success |
| existential-projection | dispatch | [48652342734](https://github.com/cohereworks/searillion/actions/runs/48652342734) | success |
| relational-composition | dispatch | [48652364048](https://github.com/cohereworks/searillion/actions/runs/48652364048) | success |
| composition-ordering | dispatch | [48652337975](https://github.com/cohereworks/searillion/actions/runs/48652337975) | success |
| composition-graft | dispatch | [48652333331](https://github.com/cohereworks/searillion/actions/runs/48652333331) | success |
| composition-families | dispatch | [48652329158](https://github.com/cohereworks/searillion/actions/runs/48652329158) | success |
| composition-bijection-diagnostics | dispatch | [48652325144](https://github.com/cohereworks/searillion/actions/runs/48652325144) | success |

The eleven dispatched workflows normally run on pull requests. No pull
request was opened, so each was dispatched manually against this branch;
"success" for the bounded-benchmark workflows means their
correctness-or-resource-bound contract held, as in R13–R17.

The `indexical-rerun` workflow ran twice on earlier commits of this
branch and produced ledger rows 2 and 3:
[48649481786](https://github.com/cohereworks/searillion/actions/runs/48649481786)
(push, declared versions, commit `bd0a496`) and
[48650629155](https://github.com/cohereworks/searillion/actions/runs/48650629155)
(dispatch, `target=latest`, commit `b3d064a`). Both succeeded, including
the `record` job's append, render, and check steps in dry-run mode.

One CI failure occurred and was fixed: the first push (`bd0a496`) failed
the three Python 3.12 cells of phase0 because the demo animation's
keyframe percentages depended on float `sum()`, which rounds differently
from Python 3.12 on. Timing is now integer arithmetic (`b3d064a`).

**Not verified in CI:**

- `release.yml` has never run. It triggers only on a `v*` tag or a manual
  dispatch, and GitHub refuses to dispatch a workflow that does not yet
  exist on the default branch (HTTP 404). Its `gates` job runs the same
  `scripts/gates.sh` that phase0 ran green, and its `owner-decisions` job
  runs the gate command confirmed locally to exit 1; the job wiring
  itself is unexercised until the branch is merged.
- The `record` job's final step (push a branch with the appended ledger)
  runs only on `main` and has not been exercised.
- The monthly schedule has not fired; scheduled workflows run only from
  the default branch.

## Stop condition

**rc1 reached** (contract section 3, condition 1): every item of
section 2 holds, and only owner decisions remain (license, delivery
channel, merge, tag). The release workflow is built so that, once the
technical gates pass, the single remaining failure is the owner-decision
job.

This is not a strategic stop. The roadmap questions listed below do not
block the candidate; they decide what the next round is.

## Owner decisions

Blocking delivery (the release gate fails until these are recorded in
`.cohere/release.json`):

1. **License.** The repository is public and has no license; the README
   says "No license has been selected yet." No license was chosen here.
   Record an SPDX identifier or `LicenseRef-Proprietary`, add the license
   file, and set `license.status` to `decided`.
2. **Delivery channel.** Set `delivery` to `public` or `private`.
3. **Merge and tag.** Merge `claude/modest-turing-0ksd5f` into `main`
   and tag `v0.1.0-rc.1`. No pull request or tag was created.

Not blocking, but yours to decide:

4. **May the rerun workflow push branches?** `indexical-rerun.yml` has
   one job with `contents: write`. On `main` (schedule, dispatch, or a
   change to the declared versions) it pushes a branch
   `indexical/ledger-<run id>` carrying the appended ledger rows and the
   regenerated findings section, for you to merge. It has no
   `pull_request` trigger. That push step has **not** been exercised: it
   only runs on `main`. If you would rather not have a writing workflow,
   delete the last two steps of the `record` job; the rows remain
   available as artifacts and `scripts/indexical.py append` records them
   by hand.
5. **Runner convention for the older workflows.** Nine R-series
   workflows still say `runs-on: ubuntu-latest` with no `timeout-minutes`
   (the recorded R9–R17 evidence was measured there). They were left
   untouched because changing the runner changes what those workflows
   measure. Moving them to `blacksmith-2vcpu-ubuntu-2404` is a one-line
   change each, best done together with residue OR-10.
6. **Issue #19** (Asana "M1" provenance) cannot be resolved from the
   repository. It is recorded as residue OR-4 and left open.
7. **Declared "current" versions.** `.cohere/indexical.json` declares
   Python 3.12 and Graphillion 2.1, the versions the evidence was
   recorded on. Moving to a newer pair is an edit to that one file (and
   the `phase0` matrix, which a test keeps in sync).

Roadmap questions for the next round (none blocks this candidate):

- **Deepen or broaden?** Deepen: OR-1 to OR-3 (node telemetry,
  adversarial families, a fused backend primitive) push the composition
  frontier and test the L001 mechanism. Broaden: OR-5 and OR-6
  (implication constraints, equivalence relations) extend the engine's
  SEAR surface at sizes already known to be feasible.
- **Is H3 (logical families) still in scope?** It is a new program, not a
  continuation (OR-8). Starting it before OR-3 means running it on a
  backend whose composition frontier is n=9.
- **Is the product the engine or the frontier map?** If the engine: OR-11
  (write the SEAR fragment down, add converse and identity) comes first.
  If the map: OR-10 and OR-7 (repetitions, a knee for every operation)
  come first, and the ledger becomes the deliverable.
