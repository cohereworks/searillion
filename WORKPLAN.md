# Work Plan

This file is the canonical execution plan for Searillion. It is expected to evolve as evidence changes the research direction. Checkmarks describe implemented/tested capability, **not** universal scalability or final SEAR-semantic certification. See `RESEARCH.md` for measured boundaries.

## rc1 boundary (closed 2026-12-10)

This round of experimentation is closed at release candidate
`0.1.0-rc.1`. Its scope is Phase 0, Phase 1, and the part of Phase 2 that
was measured (R1–R17, L001, L002). Every item below is either checked
(implemented and tested, or measured and recorded) or carries an
**Open residue** reference (`OR-n`) to the section at the end of this
file, which states what is unresolved and what the next experiment would
be. No item is left as an unchecked box, and nothing listed under Open
residue is claimed by the candidate. Reopening any `OR-n` item starts a
new round under the [lab-book protocol](labbook/PROTOCOL.md).

Consolidated write-up: [docs/FINDINGS.md](docs/FINDINGS.md). Release
status and owner decisions: [RELEASE.md](RELEASE.md).

## Current priority (after R17; L001 diagnostics independently replicated)

0. [x] Establish a reader-facing [lab-book protocol](labbook/PROTOCOL.md)
   and [experiment index](LABBOOK.md), separating purpose, falsifiable
   hypothesis, method, observed results, interpretation, and provenance.
   L001 is the first full record; older R-series evidence remains intact.
1. [x] Reconcile completed Phase 0/1 work and close superseded PR #4 without merging the pre-workspace prototype.
2. [x] Test source-row grafting with *incremental* elimination of completed R rows; preserve correlations through shared S. Compare against exact extensional oracles.
3. [x] Complete same-runner, bounded n=4–10 benchmarks of graft vs row-elimination; retain row checkpoints and resource-limit outcomes in CI artifacts (R13).
4. [x] Promote row-wise elimination as the default public composer after exactness and CI replication (R13); retain both legacy constructors as research controls.
5. **Open residue OR-1.** Measure intermediate DD node counts using a defensible backend-specific method, report instrumentation overhead, and identify the next growth knee.
6. **Open residue OR-2** (bijection, single-edge, and unrestricted controls are done: R14/R15). Compare total functions against bijections, sparse/partial, correlated, and adversarial relation families before generalizing the improvement. R14/R15 complete CI-backed bijection, single-edge, and unrestricted controls; partial/correlated/adversarial performance cases remain.
7. **Open residue OR-3.** Only if fused elimination still fails badly, specify the missing backend primitive and assess lower-level DD engines.
8. **Open residue OR-4.** Reconcile the Asana “M1 code not in repo” provenance gap
   ([issue #19](https://github.com/cohereworks/searillion/issues/19)) once
   the original task and any claimed code artifact are recoverable;
   do not mark a phantom implementation complete.
9. [x] Replicate L001's n=8 asymmetric factor controls and binomial
   row-boundary node trace in Node-24-backed GitHub Actions (R17).
   Still pending: **peak intermediate** nodes and compiler-plan alternatives
   (Open residue OR-1).
10. [x] Re-measure the recorded frontiers on a changed environment and
    build the rerun path for future version changes
    ([L002](labbook/L002-indexical-frontiers.md); declared versions in
    `.cohere/indexical.json`, append-only ledger, generated findings
    section). Repetition and single-factor controls: Open residue OR-10.

## Phase 0 — substrate and measurement

- [x] Record supported Python and Graphillion versions (Phase 0 CI matrix).
- [x] Add CI matrix covering current Graphillion plus selected historical baselines.
- [x] Establish deterministic experiment scripts and machine-readable JSONL results (central orchestration remains future work).
- [x] Capture wall time, CPU time, peak RSS, variable order, package versions, seed, and failure classification.
- **Open residue OR-1.** ZDD size/node count where available: row-boundary serialized counts exist for composition (R16/R17); generalized DD-node measurement is still incomplete.
- [x] Add explicit brute-force/combinatorial baselines and correctness oracles (for implemented operations).
- [x] Establish artifact retention for benchmark results (Actions uploads; bounded timeouts are classified).

## Phase 1 — finite SEAR kernel

- [x] Define finite carriers and stable tagged atom indexing within a compiled workspace.
- [x] Represent finite relation subsets and families of them (not yet every SEAR set construction).
- [x] Represent binary relations as subsets of Cartesian-product universes.
- [x] Implement family union/intersection/difference.
- [x] Implement projection / existential elimination.
- [x] Implement exact relational composition (several constructors, bounded frontier).
- [x] Implement exact counting without member enumeration where supported.
- [x] Validate implemented operations against explicit ground truth on small universes.

## Phase 2 — compression frontier

- [x] Full power-set baseline.
- [x] Cardinality-constrained families.
- **Open residue OR-5.** Implication/exclusion constrained families.
- [x] Structured relation families (total functions and bijections).
- **Open residue OR-6.** Equivalence relations / partitions.
- [x] Measure variable-order sensitivity (R2/R10; not exhaustive).
- **Open residue OR-2.** Construct adversarial families intended to destroy sharing.
- **Open residue OR-7** (knees are recorded for function-family construction, R4, and for composition, R13/R15). Identify the first practical failure knee for each operation, not merely construction.

## Phase 3 — logical-family experiments

Not started in this round. All nine items: **Open residue OR-8.**

- Define logical encoding independently of any claim that one encoding is optimal.
- 2-SAT family experiments.
- Horn-SAT family experiments.
- XOR/affine family experiments.
- Bounded-treewidth and small-backdoor experiments.
- Logical canonicalization / equivalence-family experiments.
- #SAT/counting comparisons.
- Random/adversarial 3-SAT near hard regimes.
- Separate decision, counting, equivalence, minimization, and rewrite-closure claims.

## Phase 4 — application probes

Promote only after the core measurements justify them. Not started in
this round. All six items: **Open residue OR-9.**

- Software execution-path families.
- Sparse/gated neural-network path or activation families.
- Constrained symbolic/text encodings.
- Configuration/design-space analysis.
- Policy/access-control relation families.
- Program-synthesis sketch spaces.

## Exit products

The primary result is not required to be a library.

A successful project may instead produce:

- an executable finite-SEAR engine;
- a reusable ZDD-backed family algebra;
- a benchmark corpus;
- encoding and variable-order heuristics;
- a map from problem structure to practical feasibility;
- well-characterized negative results showing where this approach fails.

## Open residue

Closed out of the rc1 round on 2026-12-10. Each entry states what is
unresolved and the next experiment that would resolve it. None of this is
claimed by `0.1.0-rc.1`.

### OR-1 — Intermediate and peak decision-diagram node counts

**Unresolved:** The only node telemetry is the count of nonterminal lines
in Graphillion's internal `setset.dumps()` output at row boundaries
(R16/R17). It measures retained nodes at checkpoints, not transient
peaks, it is not a public Graphillion API, and its overhead could not be
estimated from single runs (L001 recorded a negative apparent overhead).
Peak RSS of about 786 MiB at n=8 bijection composition is not explained
by 72,704 retained nodes. Compiler-plan alternatives (other elimination
schedules and atom orders for composition) are untested.
**Next experiment:** L003. Add an operation-level node probe (serialize
after every witness union and every atom elimination inside one n=7 and
one n=8 bijection composition), run five paired instrumented and
uninstrumented repetitions on one runner to bound the overhead, and
compare one alternative schedule (eliminate R columns in middle-carrier
order). The L001 mechanism predicts the binomial profile persists but its
peak moves with the schedule; an instrumentation artifact would not.

### OR-2 — Partial, correlated, and adversarial input families

**Unresolved:** Composition cost was measured for total functions,
bijections, single-edge relations, and unrestricted relations only.
Partial functions, non-factorized correlated families, and families built
to destroy sharing have exactness tests at small sizes
(`test_row_elimination_preserves_shared_s_and_cross_row_r_correlations`)
but no performance measurement, so the claim that row elimination is a
good default is not generalized beyond the measured families.
**Next experiment:** Add `partial-functions` (at most one pair per row),
`parity-correlated` (even number of pairs), and `hidden-weighted-bit`-style
adversarial families to `experiments/composition_graft.py`, each with an
independent family-equality oracle, and measure row elimination against
delayed graft at n=4–9 under the 30 s bound. A family where delayed graft
wins by more than noise falsifies "row elimination as default".

### OR-3 — Missing backend primitive and lower-level decision-diagram engines

**Unresolved:** Whether the remaining composition frontier (n=9 → 10 for
total functions) is a limit of the approach or of driving Graphillion
through its graph-oriented Python API one atom at a time. No fused
"relational product with early quantification" primitive was specified
and no other engine was tried.
**Next experiment:** After OR-1 gives operation-level node counts, write
the specification of a fused and-exists step for one target row and
prototype it against one lower-level ZDD/BDD library on the n=8 and n=9
total-function workloads with the same oracles. If the fused step does
not lower peak nodes, the frontier is structural for this encoding.

### OR-4 — Asana "M1 code not in repo" provenance gap

**Unresolved:** [Issue #19](https://github.com/cohereworks/searillion/issues/19)
is open. The original Asana task and any claimed M1 code artifact are not
recoverable from this repository, its history, or its branches
([audit reconciliation](labbook/AUDIT-2026-11-04.md)). No M1
implementation is credited.
**Next experiment:** Not an experiment: the owner recovers the original
Asana task or states that it is lost. Then reconcile its deliverables
against versioned code and tests, or close the issue as unrecoverable.

### OR-5 — Implication- and exclusion-constrained families

**Unresolved:** Families defined by pairwise implication or exclusion
constraints between atoms can be assembled from `including`/`excluding`
and set algebra, but there is no constructor, no oracle, and no
measurement of how diagram cost depends on the constraint graph.
**Next experiment:** Add a constructor taking implication and exclusion
pairs, verify it against brute force on a 3×3 universe, then measure
build time and retained nodes for chain, star, and random constraint
graphs on a 10×10 universe under row-major and constraint-local orders.

### OR-6 — Equivalence relations, partitions, and quotients

**Unresolved:** Named in H1 and in the risk register ("partition families
resist compression") but not implemented or measured. Reflexivity and
symmetry are local constraints; transitivity couples triples of atoms and
is the open question.
**Next experiment:** Build the family of equivalence relations on an
n-element carrier as relations on A×A by intersecting reflexive,
symmetric, and transitive constraint families; verify counts against Bell
numbers for n ≤ 7; record the knee under the 30 s bound and compare it
with Graphillion's native partition construction on the complete graph.

### OR-7 — First failure knee for every operation

**Unresolved:** Knees are recorded for function-family construction
(R4) and for composition (R13/R15). Product and projection were measured
only on factorized inputs where they are cheap (R7/R8); union,
intersection, and difference have no cost measurement at all.
**Next experiment:** For projection, eliminate one signature from the
*correlated* joint family that row elimination produces (S,T joint at
n=6–9) and from a parity-correlated product; for set algebra, intersect
two function families compiled under conflicting pair orders. Record the
first n that hits the 30 s bound for each operation.

### OR-8 — Phase 3: logical-family experiments (H3)

**Unresolved:** All of it. No logical encoding exists. H3 is untested:
2-SAT, Horn-SAT, XOR/affine, bounded-treewidth and small-backdoor,
canonicalization, #SAT comparison, and hard random 3-SAT are not started,
and decision, counting, equivalence, minimization, and rewrite-closure
claims remain unseparated because none is made.
**Next experiment:** Define one encoding (variables as atoms, the
solution family of a CNF as a ZDD) with a brute-force oracle for up to 16
variables, then run 2-SAT chains and random 2-SAT against an off-the-shelf
#SAT counter as baseline. This needs a roadmap decision first (see
RELEASE.md), because it is a new program, not a completion of this one.

### OR-9 — Phase 4: application probes (H4)

**Unresolved:** All of it: execution-path families, sparse neural-network
path or activation families, constrained symbolic or text encodings,
configuration spaces, policy and access-control relations, and
program-synthesis sketch spaces. The work plan's own rule applies:
promote only after the core measurements justify them.
**Next experiment:** The cheapest probe that reuses the existing engine
unchanged is policy and access-control: model user→role and
role→permission as relation families and ask, by composition, which
user→permission relations are reachable. Sizes above n=9 need OR-3 first.

### OR-10 — Repetition and single-factor controls for environment dependence

**Unresolved:** L002 records one run per environment. A probe that
completes near the bound cannot be told apart from a moved frontier
without repetition, and a "latest" row changes Python and Graphillion
together. The nine R-series workflows that still run on `ubuntu-latest`
have not been re-run on the declared Blacksmith runner as a matched set.
**Next experiment:** Five repetitions of each near-bound probe per
environment, reporting completion fraction; then Python-only,
Graphillion-only, and runner-only variations with the other two pinned.
Replace the fixed 30 s rule with a fitted time-to-completion curve if the
frontier moves under repetition.

### OR-11 — SEAR surface beyond finite binary-relation families

**Unresolved:** The engine expresses carriers, binary relations as
subsets of A×B, families of them, and composition. It does not express
SEAR's axioms or constructions as such: tabulations, power-set objects as
carriers, relation converse, identity relations as first-class values,
function application, or quotients. "Finite SEAR" in this repository
means this fragment only; no semantic certification against SEAR has
been attempted.
**Next experiment:** Write the fragment down as a short specification
(which SEAR notions map to which engine operations), add converse and
identity as family operations with oracles, and test whether tabulation
(a relation as a jointly injective pair of functions) can be expressed by
composition and projection without enumeration at n ≤ 6.
