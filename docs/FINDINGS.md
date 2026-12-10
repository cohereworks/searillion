# Searillion findings (round closed at 0.1.0-rc.1, 2026-12-10)

This is the consolidated write-up of the first round of experiments. It
adds nothing that was not measured. The chronological record is the
append-only [research ledger](../RESEARCH.md) (R0–R17); the experiment
register and full experiment records are the [lab book](../LABBOOK.md)
([L001](../labbook/L001-bijection-composition.md),
[L002](../labbook/L002-indexical-frontiers.md)). Where this document and a
ledger entry differ, the ledger entry is the evidence and this document
is wrong.

## Research question

When can finite SEAR-style objects (sets, binary relations, and families
of relations) and operations on them (set algebra, projection,
composition) be held as compressed ZDD-backed families strongly enough
that manipulating the whole family is materially cheaper than enumerating
its members, and where exactly does that stop being true?

The project is two-sided on purpose: exploit the win zone, and map the
failure frontier. It does **not** claim that ZDDs change worst-case
complexity. The working picture, from the lab book:

> input constraint structure → atom ordering → construction/elimination
> schedule → intermediate ZDD shape → time/memory → exact output.

Four hypotheses were stated in R0. Their status after this round:

| Hypothesis | Status |
| --- | --- |
| H1: Graphillion/ZDDs support a useful finite fragment of SEAR | **Supported for a fragment**: carriers, binary relations, relation families, set algebra, product, existential projection, exact composition. Quotients and equivalence constructions were not attempted (Open residue OR-6, OR-11). |
| H2: for structured families, cost follows diagram structure, not family cardinality | **Supported, with a measured boundary**: cardinality is a poor predictor in both directions (findings 1, 4, 6, 7). |
| H3: logical forms and derivation families compress usefully | **Not tested.** No experiment was run (OR-8). |
| H4: SEAR bridges ZDD techniques to non-graph applications | **Not tested.** No experiment was run (OR-9). |

## Method

- **Engine.** A Python package over [Graphillion](https://github.com/takemaru/graphillion).
  A relation R ⊆ A×B is a set of tagged bipartite edges; a family of
  relations is one ZDD. Several typed relation signatures are compiled
  into one shared workspace with an explicit, recorded atom order.
- **Oracles.** Every implemented operation is checked on small universes
  against explicit enumeration. Larger results are checked by exact
  family equality against an independently constructed family, not by
  count alone. A correct count is not treated as an extensional oracle.
- **Measurement.** Deterministic exhaustive families (no random seed).
  Wall time, CPU time, process peak RSS, Python, platform, and Graphillion
  version are recorded per row as JSONL. Build time is reported
  separately from constraint, projection, and count time.
- **Bound.** A probe that does not finish in 30 s is classified
  `resource_bound` and kept as a boundary observation. A timeout is never
  counted as a result. "Frontier n → m" means n completed and m hit the
  bound.
- **Replication.** Local measurements are labeled exploratory until an
  independent GitHub Actions run reproduces them; raw per-job JSONL is
  kept as workflow artifacts and derived summaries are tracked in
  [`experiments/results/`](../experiments/results/).
- **Record keeping.** Recorded evidence is not rewritten. Corrections are
  new entries (R2 corrects R1's interpretation; R12 corrects R9–R11's).

### Evidence levels

The labels are those of the [lab-book protocol](../labbook/PROTOCOL.md):
**Exploratory** (local, not replicated), **Reproduced** (same qualitative
result on independent CI), **Exact output verified** (compared with an
independent extensional or family-equality oracle), **Bounded** (an
explicit timeout; no correctness claim for that case), **Unresolved**
(competing explanations not discriminated). Labels can coexist.

Unless a row says otherwise, numbers below were measured with Graphillion
2.1 on Python 3.12 on GitHub-hosted Ubuntu runners in November 2026, one
run each. They are quoted with that environment because they depend on it;
see [Indexical ledger](#indexical-ledger-generated).

## Findings

### 1. The first scale limit for total functions was a variable-ordering artifact

For all total functions on an 11×11 universe (about 2.85×10^11
relations), build cost moved from 26.64 s and 4,696,920 KiB peak RSS to
0.039 s and 30,228 KiB by changing only the atom order (R2). The
dominant factor is constraint locality relative to variable order:
row-major order keeps each "exactly one pair per row" block contiguous.
R1's original reading, that the family itself was expensive, is retained
in the ledger and superseded by R2.

*Evidence:* R1, R2. Reproduced; exact counts. *Limit:* eight
order/traversal combinations at one size, not an exhaustive order search.

### 2. With a locality-preserving order the function-family frontier is n = 18 → 19

Row-major, `as-is` traversal: n=16 (16^16 functions) builds in 3.60 s and
493,592 KiB; n=18 in 19.30 s and 2,034,352 KiB; n=19 and above do not
finish in 30 s (R3, R4). Ordering postpones the knee; it does not remove
the growth.

*Evidence:* R3, R4. Bounded; exact counts for completed sizes; single
runs. *Limit:* a frontier for this encoding, backend, and runner class
only.

### 3. Graphillion's process-global universe is a correctness hazard that the engine now guards

Creating a second relation universe replaces Graphillion's global edge
table while older ZDDs still exist; an older 2×2 family could then
report 512 members (R5). The engine stamps each compilation with a
generation and raises on stale use, and a shared multi-signature
workspace lets several relation types coexist safely (R6).

*Evidence:* R5, R6, regression tests, [audit reconciliation](../labbook/AUDIT-2026-11-04.md).
*Limit:* direct calls to `GraphSet.set_universe()` outside the engine are
not detected.

### 4. Products of independent families are nearly free, and projection is cheap on factorized families

Joining two already-built n=16 function families into 16^32 = 2^128
relation-choice pairs took about 0.00015 s; counting the result took
about 0.00021 s (R7). Existentially eliminating an entire 256-atom
signature from that product took about 0.044 s and recovered the factor
exactly (R8). Factor construction (3.4–4.9 s) dominated.

*Evidence:* R7, R8. Exact output verified; single runs. *Limit:* measured
only on factorized inputs. Projection cost on entangled families was not
isolated (OR-7).

### 5. Exact relational composition works; when variables are eliminated matters more than variable order

The family {S∘R | R ∈ F_R, S ∈ F_S} is computed exactly, without
enumerating pairs. Three constructors were measured on total functions:

| Constructor | Frontier under 30 s | n=5 constraint time | n=5 peak RSS | Entry |
| --- | --- | ---: | ---: | --- |
| Filter (F_R × F_S × P(T), then constrain) | 5 → 6 | 2.44–2.89 s | 399–409 MiB | R9, R11 |
| Deterministic graft (no P(T) factor) | 5 → 6 | 1.19–1.55 s | about 207–217 MiB | R11, R13 |
| Graft with early row elimination | **9 → 10** | 0.022 s | 27,668 KiB | R12, R13 |

Eliminating each source row of R as soon as its target row is complete
reduced n=5 constraint time by about 54× and peak RSS by 7.7× on
comparable CI runners, and moved the frontier from 5 → 6 to 9 → 10. The
earlier cliff was a property of delayed elimination, not of exact
composition. Row elimination is the default `compose()`; the other two
constructors are kept as research controls.

*Evidence:* R9–R13. Reproduced; exact output verified by family equality
for every completed case; n=10 bounded at row 6 of 10. *Limit:* total
functions only; growth from n=8 (2.89 s) to n=9 (12.44 s) is still steep
and is not claimed to be polynomial.

### 6. Composition cost depends on the structure of the input families, not on input or output cardinality

Same workspace, order, and default constructor, varying only the input
constraints (R14, R15):

| Input families | Frontier under 30 s | Largest completed case |
| --- | --- | --- |
| Total functions | 9 → 10 | n=9: 387,420,489 outputs in 12.44 s |
| Bijections | 8 → 9 | n=8: 40,320 outputs in 7.55 s |
| Unrestricted relations | 4 → 5 | n=4: 65,536 outputs in 1.02 s |
| Single-edge relations | none found up to n=12 | n=12: 145 outputs in 0.13 s |

At n=8, producing 40,320 bijections cost more (7.55 s, 803,812 KiB) than
producing 16,777,216 functions (2.89 s, 399,120 KiB).

*Evidence:* R14 (exploratory), R15 (reproduced; exact output verified for
completed cases; bounded cases have no correctness claim). *Limit:* four
family shapes; partial, correlated, and adversarial families were not
measured (OR-2).

### 7. Why bijections cost more: row-boundary state follows a binomial profile

For bijection composition at n=5–8, the number of serialized nonterminal
nodes after eliminating k source rows matched the empirical expression
n·2^(n−1)·(C(n,k)+1) at every checkpoint, peaking at 72,704 nodes at
row 4 for n=8; total functions grow linearly from 8,006 to 15,118
(R16, R17, L001). One-factor substitutions at n=8 show the cost is
directional. With R ranging over bijections and S fixed to the identity:
0.044 s. R total functions, S bijections: 0.266 s. R bijections, S total
functions: 15.656 s.

*Evidence:* L001; R16 (exploratory), R17 (all nine diagnostics
reproduced in CI with exact family oracles). *Level of the explanation:*
**Unresolved** as a mechanism. The observations fit "the elimination
state tracks which middle-carrier elements injective rows have used",
but the node count is a retained-checkpoint count from an internal
serialization format, not a transient peak, and the coefficient is an
empirical fit at four sizes, not a theorem (OR-1).

### 8. Frontier positions and exact outputs carried over to new environments; timings did not

[L002](../labbook/L002-indexical-frontiers.md), preregistered before any
run, re-measured the frontier probes through the unmodified experiment
runners on three environments other than the one the R-series used: a
local container (Python 3.10), the declared CI runner (Blacksmith, Python
3.12), and the same runner class with the newest Python available
(3.14). Graphillion was 2.1 in all three; no newer release exists.

- All five frontier pairs were unchanged in all three rows.
- Every completed probe passed its exact oracle or closed-form count, the
  bijection node profile matched the formula at every checkpoint, and
  peak RSS for the composition probes stayed within about 2% of the
  R-series values.
- Timings moved, and not uniformly. On the declared runner, composition
  of total functions at n=9 took 23.1 s of the 30 s bound against 12.4 s
  in R13, while function-family construction at n=18 took 18.8 s against
  19.3 s. Two CI rows on the same runner class differed from each other
  by up to 1.5× on the same probe, in both directions.

*Evidence:* L002; ledger rows 1–3 in the generated section below.
Reproduced for exact outputs and frontier positions (two independent CI
runs plus one local run); exact output verified. *Limit:* one run per
environment, so run-to-run spread, Python version, and runner instance
are not separated, and a frontier with a 23% margin can flip on noise
(OR-10). The effect of a newer Graphillion is unmeasured because none
exists yet; the scheduled rerun will record it when one does.

## Negative and adverse results

These are results, not omissions.

- **Simple global variable orders do not fix composition.** Five
  workspace-wide orders were tried at n=5 and n=6; none completed n=6,
  and two were more than twice as slow as the baseline at n=5 (R10).
- **Removing the unconstrained target factor did not move the frontier.**
  Deterministic grafting halved memory at n=5 and still failed at n=6,
  7, and 8 (R11).
- **Row elimination is not uniformly better.** For single-edge families
  at n=9, delayed graft was faster end to end (0.0498 s versus 0.0593 s)
  on separate CI runners (R15). The gap is small and unrepeated; it is a
  counterexample to blanket superiority, not a ranking.
- **Unrestricted inputs hit the bound at n=5** even though building the
  inputs is trivial, and the delayed-graft constructor timed out at n=4
  on them (R15).
- **Bijection composition stops at n=8 → 9**, earlier than total
  functions, with a far smaller output (R15).
- **Every frontier is still a steep growth curve.** No operation was
  shown to scale polynomially; the function family stops at 18 → 19 and
  the best composer at 9 → 10 (R4, R13).
- **An early interpretation was wrong.** R1 attributed the n=12
  function-family blow-up to the family; R2 showed it was ordering. R9–R11
  attributed the n=5 → 6 composition cliff to semantic entanglement; R12
  showed much of it was delayed elimination. Both originals remain in the
  ledger.
- **A correctness bug existed** in the first wrapper (stale universes
  decoding against a replaced backend table, R5). It is guarded, not
  eliminated at the backend.
- **Node telemetry is weak.** Serialized row-boundary counts are the only
  diagram-size measurement; one pair of local runs showed a *negative*
  apparent instrumentation overhead, which means single runs cannot
  estimate it (L001).
- **A provenance gap is open.** An external audit reported Asana-recorded
  "M1" code that is not in the repository. It could not be found in the
  content, history, or branches, and is not credited
  ([issue #19](https://github.com/cohereworks/searillion/issues/19), OR-4).
- **Not attempted:** equivalence relations and quotients, implication and
  exclusion constraints, adversarial families, all logical-family
  experiments (H3), and all application probes (H4).

## Limits

- **One backend, one encoding.** Every number is for Graphillion driven
  through its Python API with tagged bipartite-edge atoms. Nothing here
  is a statement about ZDDs in general or other engines (OR-3).
- **Small n.** The largest composed universes are 9×9; the largest
  constructed are 18×18. "Enormous families" refers to family
  cardinality (up to 2^128 choice pairs), not carrier size.
- **Single runs.** Almost every timing is one execution on a shared CI
  runner. Ratios such as 54× are workload- and runner-specific.
- **The 30 s bound is a convention.** A frontier pair says where one
  bound fell on one class of machine. It is not a complexity statement,
  and near-bound cases can flip with noise.
- **RSS is not diagram size.** Peak RSS is a process high-water mark that
  includes the allocator and the interpreter.
- **Benchmark selection.** The measured families are highly regular.
  Risk 8 of the register (favoring compressible examples) is only
  partly addressed by the unrestricted and bijection controls.
- **"Finite SEAR" means a fragment.** Carriers, binary relations,
  families, set algebra, product, projection, and composition. No SEAR
  axiom, tabulation, or quotient is modeled, and no semantic
  certification against SEAR was attempted (OR-11).
- **The product surface is the demo.** The capabilities the candidate
  claims are exactly the scenes in
  [`demo/storyboard.json`](../demo/storyboard.json), each defended by
  tests. Anything else in this document is a research observation.

## What would change these conclusions

The next discriminating experiments are listed, one per open question, in
the [Open residue](../WORKPLAN.md#open-residue) section of the work plan.

## Indexical ledger (generated)

Findings 2, 5, 6, and 7 depend on "the current" Graphillion, Python, and
CI runner. Those change without any edit to this repository, so the
frontier probes are re-run by a scheduled workflow and each run appends a
row to a ledger. The tables below are rebuilt from that ledger.

<!-- BEGIN GENERATED: indexical-ledger (python scripts/indexical.py render) -->

This section is generated from [`experiments/ledger/indexical.jsonl`](../experiments/ledger/indexical.jsonl). Do not edit it by hand; run `python scripts/indexical.py render`. CI fails if it is out of date.

**Declared current versions** ([`.cohere/indexical.json`](../.cohere/indexical.json)): Python 3.12, Graphillion 2.1, runner `blacksmith-2vcpu-ubuntu-2404`, JavaScript actions on node24. Time bound: 30 s per probe, whole process.

### Environments measured

| Row | Recorded (UTC) | Version set | Python | Graphillion | Where | Evidence |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-10T21:09:39Z | local | 3.10.20 | 2.1 | local, Intel(R) Xeon(R) Processor @ 2.10GHz, 4 cores | local run |
| 2 | 2026-12-10T21:21:00Z | declared | 3.12.14 | 2.1 | CI `blacksmith-2vcpu-ubuntu-2404`, AMD EPYC, 2 cores | [run 48649481786](https://github.com/cohereworks/searillion/actions/runs/48649481786) |
| 3 | 2026-12-10T21:29:05Z | latest | 3.14.7 | 2.1 | CI `blacksmith-2vcpu-ubuntu-2404`, AMD EPYC, 2 cores | [run 48650629155](https://github.com/cohereworks/searillion/actions/runs/48650629155) |

### Frontier positions under the time bound

Each cell is *largest n completed → smallest n that hit the bound* among the sizes probed. **Bold** marks a cell that differs from the recorded reference. One run per row: a single differing cell is an observation to repeat, not yet a moved frontier.

| Row | function-build | compose-functions | compose-bijections | compose-unrestricted | compose-functions-delayed-graft |
| ---: | --- | --- | --- | --- | --- |
| recorded reference | 18 → 19 (R4) | 9 → 10 (R13) | 8 → 9 (R15) | 4 → 5 (R15) | 5 → 6 (R11, R13) |
| 1 | 18 → 19 | 9 → 10 | 8 → 9 | 4 → 5 | 5 → 6 |
| 2 | 18 → 19 | 9 → 10 | 8 → 9 | 4 → 5 | 5 → 6 |
| 3 | 18 → 19 | 9 → 10 | 8 → 9 | 4 → 5 | 5 → 6 |

### Structural checks and ratios

| Row | Completed probes with exact oracle or closed-form count | Bijection node formula, n=5–8 | Greedy ÷ as-is build, n=10 | Bijections n=8 (s) | Functions n=8 (s) | Function build n=18 (s) | Functions n=9 (s) |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 14 of 14 | 4 of 4 traces match | 35× | 10.983 | 4.234 | 24.855 | 20.242 |
| 2 | 14 of 14 | 4 of 4 traces match | 266× | 8.791 | 5.414 | 18.756 | 23.086 |
| 3 | 14 of 14 | 4 of 4 traces match | 339× | 13.443 | 4.140 | 21.833 | 20.387 |

Composition times are constraint construction only (factor builds and final projection excluded), as in R13–R17. A dash means the probe hit the bound before that phase finished.

### Drift against the declared versions

Newest `latest` row (row 3, 2026-12-10T21:29:05Z): Python 3.14.7, Graphillion 2.1. Python is ahead of the declared version. Graphillion matches the declared version.

<!-- END GENERATED: indexical-ledger -->
