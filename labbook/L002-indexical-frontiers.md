# L002 — Do the recorded frontiers survive a change of runner, Python, and Graphillion? (2026-12-10; preregistered, first rows recorded)

**Date:** 2026-12-10. **Status:** see [Findings](#findings-observed) and
the generated ledger section of [docs/FINDINGS.md](../docs/FINDINGS.md#indexical-ledger-generated).
**Related evidence:** [R4](../RESEARCH.md#r4--locality-preserving-function-family-frontier-narrows-to-n1820),
[R11](../RESEARCH.md#r11--deterministic-target-grafting-halves-memory-at-n5-but-does-not-move-the-n6-frontier),
[R13](../RESEARCH.md#r13--github-actions-confirms-r12-row-elimination-becomes-default),
[R15](../RESEARCH.md#r15--structural-controls-replicated-in-ci-row-graft-is-not-uniformly-optimal),
[R17](../RESEARCH.md#r17--independent-ci-reproduces-the-bijection-node-profile-and-asymmetric-controls).

## Purpose and significance

Every frontier in the research ledger is stated "under this exact backend,
ordering, host class, and 30 s cap". All of them were measured with
Graphillion 2.1 on Python 3.12 on GitHub-hosted Ubuntu runners in
November 2026. Those are **indexical** facts: "the current Graphillion",
"the current Python", and "the runner CI gives us" all change without
anyone editing this repository. This repository's CI has since moved to
Blacksmith runners, so the hardware under the recorded numbers is already
not the hardware a new run gets.

The question: which recorded results are properties of the *construction*
(and should survive any environment), and which are properties of the
*environment* (and must be re-measured whenever it moves)? The answer
decides how the findings may be quoted, and it is the reason the
repository now carries a rerun path instead of a single frozen number.

## Hypothesis and falsifiers

Written on 2026-12-10 **before** the first run of the suite on any machine.

- **H1 (structural results are environment-independent).** Exact counts,
  exact family-equality oracles, and the row-boundary serialized node
  counts for bijection composition (`n * 2^(n-1) * (binomial(n,k)+1)`,
  n=5–8) reproduce exactly on every environment that can run the suite.
  *Falsifier:* any completed probe with a different count, a failed
  oracle, or one differing node count. (A differing node count under an
  unchanged Graphillion version would be a real surprise; under a new
  Graphillion version it would show the `setset.dumps()` diagnostic is
  version-specific, as L001 already warns it may be.)
- **H2 (frontier positions are stable under this runner change).** Under
  the same 30 s whole-process bound, each recorded frontier pair is
  unchanged: function-family build 18 → 19 (R4), row-elimination
  composition of total functions 9 → 10 (R13), of bijections 8 → 9 (R15),
  of unrestricted families 4 → 5 (R15), and delayed-graft composition of
  total functions 5 → 6 (R11/R13).
  *Falsifier:* any pair moves in either direction on any environment.
  Stated expectation before running: the pairs with a wide time margin in
  the original record (bijections n=8 at 7.6 s of 30 s; unrestricted n=4
  at 1.0 s; delayed graft n=5 at 1.2 s) should hold; the function-build
  pair is the most exposed, because n=18 used 19.3 s of the 30 s bound.
- **H3 (qualitative ratios survive).** The R2 ordering contrast (greedy
  versus `as-is` traversal at n=10, row-major) stays above two orders of
  magnitude in build time, and bijection composition at n=8 stays slower
  than total-function composition at n=8 (L001's anomaly).
  *Falsifier:* either ratio collapses below 10× (ordering) or inverts
  (bijections faster than functions).

## Method and controls

- Apparatus: [`experiments/indexical_suite.py`](../experiments/indexical_suite.py)
  runs a fixed list of probes by invoking the **unmodified** R-series
  runners [`function_ordering.py`](../experiments/function_ordering.py) and
  [`composition_graft.py`](../experiments/composition_graft.py), each in a
  fresh process, sequentially, under `limit_seconds` from
  [`.cohere/indexical.json`](../.cohere/indexical.json) (30 s). The bound
  covers the whole process, including interpreter start and factor
  builds, matching the `timeout 30s python ...` rule of the original
  workflows.
- Probes (22): function build, `as-is`/row-major, n=16, 18, 19; ordering
  contrast n=10 greedy versus `as-is`; row-elimination composition of
  total functions n=8, 9, 10; bijections n=8, 9; unrestricted n=4, 5;
  single-edge n=12; delayed-graft total functions n=5, 6; bijection
  row-boundary node traces n=5, 6, 7, 8 with opt-in `--zdd-nodes`.
- Encoding, as in R13–R17: tagged relation-edge atoms,
  signature-major/row-major order, `as-is` traversal. Exhaustive
  deterministic families; **no seed**.
- Oracles: completed composition probes pass exact GraphSet equality
  against an independently constructed target family inside the runner
  (it asserts, so a wrong family is an `error`, not a `completed`);
  function builds compare the exact count with n^n.
- Environments: every environment that produces a row is described in the
  row itself (Python, Graphillion, platform string, CPU model, core count,
  memory, runner label and image, run ID, commit). The first rows are one
  local container run and one CI run on the declared current versions;
  scheduled runs add a "latest" environment (newest Python 3 and newest
  Graphillion on PyPI) from then on.
- Classification: `completed`, `resource_bound` (timeout; last completed
  row and high-water RSS kept), or `error` (anything else; fails the job).
- Recording: one JSON row per run, appended to
  [`experiments/ledger/indexical.jsonl`](../experiments/ledger/indexical.jsonl)
  by `scripts/indexical.py append`, which chains each row to the SHA-256 of
  the previous line. Rows are never edited or removed.

## Findings (observed)

No row existed when the sections above were written. Observations are
recorded in the addenda below, in the order they were measured, and the
per-row table is generated from the ledger into
[docs/FINDINGS.md](../docs/FINDINGS.md#indexical-ledger-generated).

## Interpretation and significance

Recorded in the addenda, after the measurements. What this entry
establishes independently of any outcome: the frontier numbers in R1–R17
are quoted with their environment, and a rerun on a new environment adds
a ledger row instead of replacing a number.

## Alternative explanations and limits

- **One run per environment.** Each row is a single execution. A probe
  that finishes near the bound (function build n=18) can flip between
  `completed` and `resource_bound` from timing noise alone; one row
  cannot distinguish a moved frontier from an unlucky run.
- **Whole-process bound.** The limit includes interpreter start, imports,
  and factor builds, so it is slightly stricter than the constraint-only
  times tabulated in R13–R17.
- **Sequential probes share a machine.** Page cache, allocator state, and
  thermal or noisy-neighbor effects are not controlled.
- **RSS is a process high-water mark**, not diagram size; node counts are
  retained serialized nodes at row boundaries, not transient peaks (L001).
- **Runner identity is partly opaque.** The CPU model string and core
  count are recorded; the hypervisor's scheduling and the Node runtime of
  the JavaScript actions are declared, not measured.
- **Graphillion version confound.** A "latest" row changes Python and
  Graphillion together; attributing a difference to one of them needs the
  declared-versions row from the same run as a control.

## Next discriminating experiment

Run each near-bound probe five times per environment and report the
completion fraction instead of a single classification; then vary one
factor at a time (Python only, Graphillion only, runner only) with the
others pinned. If a frontier pair moves under repetition on a fixed
environment, the 30 s rule should be replaced by a time-to-completion
curve with a fitted growth rate, which is comparable across hardware.

## Reproduction and evidence

From the repository root after `pip install -e '.[dev]'`:

```bash
python experiments/indexical_suite.py --output /tmp/row.json     # about 4 minutes
python scripts/indexical.py append /tmp/row.json                  # append to the ledger
python scripts/indexical.py render                                # rebuild the generated section
python scripts/indexical.py check                                 # what CI runs
```

- Declared versions: [`.cohere/indexical.json`](../.cohere/indexical.json).
- Workflow: [`indexical-rerun.yml`](../.github/workflows/indexical-rerun.yml)
  (monthly schedule, manual dispatch, and on changes to the declared file).
- Ledger: [`experiments/ledger/indexical.jsonl`](../experiments/ledger/indexical.jsonl).
- Guard tests: [`tests/test_indexical.py`](../tests/test_indexical.py).

## Corrections / addenda

### 2026-12-10: method correction, 19 probes

The method section above says "Probes (22)". The list that follows it is
correct and has 19 probes (2 ordering, 3 function-build, 3 + 2 + 2
row-elimination composition, 2 delayed-graft, 1 single-edge, 4 node
traces). The count was a writing error made before the first run; the
suite was not changed.

### 2026-12-10: ledger row 1, local container

First row, recorded 2026-12-10T21:09:39Z on the development container:
Python 3.10.20, Graphillion 2.1, Linux 6.18.44 x86-64, Intel Xeon
2.10 GHz, 4 cores, 15.7 GiB. Origin `local`: this is **not** a CI row and
the host was shared with unrelated workloads during the run.

| Probe | Classification | Key time (s) | Peak RSS (KiB) | Exactness |
| --- | --- | ---: | ---: | --- |
| function-order as-is n=10 | completed | 0.139 build | 26,680 | count = 10^10 |
| function-order greedy n=10 | completed | 4.861 build | 693,680 | count = 10^10 |
| function-build n=16 | completed | 16.153 build | 471,576 | count = 16^16 |
| function-build n=18 | completed | 24.855 build | 2,147,836 | count = 18^18 |
| function-build n=19 | resource_bound | – | – | – |
| compose-functions n=8 | completed | 4.234 constraint | 400,264 | family equality |
| compose-functions n=9 | completed | 20.242 constraint | 1,499,368 | family equality |
| compose-functions n=10 | resource_bound at row 4/10 | – | 1,520,760 | – |
| compose-bijections n=8 | completed | 10.983 constraint | 805,768 | family equality |
| compose-bijections n=9 | resource_bound at row 4/9 | – | 1,561,400 | – |
| compose-unrestricted n=4 | completed | 2.316 constraint | 213,936 | family equality |
| compose-unrestricted n=5 | resource_bound at row 1/5 | – | 121,924 | – |
| delayed-graft functions n=5 | completed | 2.282 constraint | 217,312 | family equality |
| delayed-graft functions n=6 | resource_bound | – | 24,520 | – |
| compose-single-edge n=12 | completed | 0.286 constraint | 37,872 | family equality |
| bijection node trace n=5 | completed | 0.039 constraint | 28,024 | family equality; formula matches |
| bijection node trace n=6 | completed | 0.212 constraint | 48,972 | family equality; formula matches |
| bijection node trace n=7 | completed | 1.954 constraint | 210,804 | family equality; formula matches |
| bijection node trace n=8 | completed | 11.629 constraint | 810,284 | family equality; formula matches |

Row-boundary nodes at n=8: 9,216, 29,696, 58,368, 72,704, 58,368,
29,696, 9,216, 2,048, identical to R17.

**Against the hypotheses, for this row only:**

- **H1 held.** All 14 completed probes passed their exact oracle or
  closed-form count; all four node traces match the formula at every
  checkpoint. Graphillion was the same version (2.1) as in R17, so this
  says nothing yet about a different Graphillion.
- **H2 held.** All five frontier pairs are where the R-series put them.
  The margins shrank: function build n=18 used 24.9 s of 30 s and
  composition of total functions n=9 used 20.2 s (12.4 s in R13).
- **H3: one prediction missed, no falsifier triggered.** Bijections at
  n=8 stayed slower than total functions at n=8 (10.98 s versus 4.23 s).
  The ordering contrast was 35× (4.861 s ÷ 0.139 s), **not** the "above
  two orders of magnitude" predicted from R2's 131×; it stayed above the
  10× falsifier. The as-is probe was the first process of the suite and
  took 0.139 s against 0.0235 s in R2, so the smaller ratio comes mostly from a
  slower fast case, not from a faster greedy build.
- **Do not read the times as hardware speed.** Function build n=16 took
  16.2 s here against 3.60 s in R3, while n=18 took 24.9 s against
  19.3 s. A 4.5× slowdown at n=16 next to a 1.3× slowdown at n=18 is not
  a property of the CPU; it is contention on a shared host during one
  run. This is the "one run per environment" limit, observed.
