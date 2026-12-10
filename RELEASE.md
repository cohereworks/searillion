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

CI results for the pushed branch are recorded in the next section.

### CI evidence

Pending: recorded after the first push of this branch.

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
