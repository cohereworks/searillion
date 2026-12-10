# Searillion

**SEAR over ZDDs: a research engine for representing and manipulating enormous structured families of finite binary relations without explicit enumeration, and for mapping exactly where that compression stops paying.**

Searillion is an experimental research project investigating whether finite fragments of SEAR can provide a natural semantic surface over ZDD-backed families of subsets, initially using Graphillion.

The project is deliberately two-sided:

1. **Exploit the win zone.** Identify problems where a compact decision-diagram representation lets us retain, transform, count, project, compose, or constrain families that are infeasible to enumerate directly.
2. **Map the failure frontier.** Construct adversarial cases and measure where ZDD size, variable ordering, projection, composition, or representation churn recover the exponential cost.

## Core hypothesis

A large class of finite combinatorial problems can be represented as structured families of subsets of a suitably chosen universe. SEAR gives a compact language for sets, elements, and relations; ZDDs may give a compact executable representation when those families contain sufficient repeated structure.

This is **not** a claim that exponential complexity disappears. The central empirical question is where complexity migrates and when the resulting representation is practically advantageous.

## Implemented feature set

Release candidate `0.1.0-rc.1` claims exactly the capabilities below.
Each one is a scene in [`demo/storyboard.json`](demo/storyboard.json),
replayed and checked in CI, and defended by the tests the scene names.
Anything not in this list is not claimed.

1. **Finite carriers** with distinct elements (scene `carriers`).
2. **Relation families** over A×B: the full power set, exact-cardinality
   families, explicit families, the empty family (scene `relation-families`).
3. **Set algebra** on families: include or exclude a pair, union,
   intersection, difference (scene `set-algebra`).
4. **Structured families**: all total functions, all bijections
   (scene `structured-families`).
5. **Exact counting without enumeration**, including counts beyond
   `len()`'s range (scene `counting`).
6. **Stale-universe guard**: a family from a replaced backend universe
   raises instead of answering wrongly (scene `universe-guard`).
7. **Shared workspace** for several typed relation signatures, with an
   optional explicit atom order (scene `workspace`).
8. **Joint families**: the product of families on different signatures,
   decodable per signature (scene `product`).
9. **Existential projection** of a joint family onto one signature
   (scene `projection`).
10. **Exact relational composition** of two families, checked against a
    brute-force oracle (scene `composition`).
11. **Three composition constructors** that build the same family; row
    elimination is the default (scene `constructors`).
12. **Family-equality oracles** against independently built targets
    (scene `family-oracles`).
13. **Strict typing bounds**: look-alike carriers, repeated signatures,
    and cross-universe algebra are rejected (scene `typing-bounds`).
14. **Measurement rows** with timings, memory, and versions, as JSONL
    (scene `measurement`).

### Demo

```bash
uv venv && uv pip install -e '.[dev]'    # or: pip install -e '.[dev]'
source .venv/bin/activate
python demo/run.py                        # replay all scenes, check them, rebuild demo/out/
```

The replay is deterministic and takes a few seconds. It writes a
[narrated transcript](demo/out/transcript.txt), an
[asciicast](demo/out/demo.cast) (`asciinema play demo/out/demo.cast`), and
a self-playing [captioned animation](demo/out/demo.svg). The narration is
text; no audio is synthesized.

![Narrated demo animation](demo/out/demo.svg)

## Research directions beyond this candidate

The first three items below are implemented as a fragment (see above).
The rest are directions only: nothing has been built or measured for them, and each is
listed with its next experiment under
[Open residue](WORKPLAN.md#open-residue).

- finite SEAR representation over Graphillion/ZDDs;
- power-set and constrained-family baselines;
- relational composition and projection;
- equivalence relations and quotients;
- logical canonicalization and derivation-family compression;
- software execution-path families;
- neural-network path/activation families where discretization and sparsity make the problem suitable;
- constrained symbolic/text encodings;
- adversarial constructions designed to force decision-diagram blow-up.

## Research posture

- Explicit baselines beside every symbolic result.
- [Lab book](LABBOOK.md): purpose → falsifiable hypothesis → method → findings
  → interpretation/significance, with reproducible measurements and caveats.
- Wall time, CPU time, memory, decision-diagram size, ordering, and environment captured where possible.
- Negative results are first-class results.
- Claims graduate only when reproducible.
- Frozen experimental evidence is not rewritten to improve the narrative.
- Repository-local plans and evidence are canonical.

## Status

Release candidate `0.1.0-rc.1` of the first experimental round: an
**experiment with a product**. The experiment is written up in
[docs/FINDINGS.md](docs/FINDINGS.md); the product is the relation-family
engine with the V1 scope listed above. Release state, stop condition, and
the decisions that remain with the owner are in [RELEASE.md](RELEASE.md);
changes are in [CHANGELOG.md](CHANGELOG.md). The work plan's bounds for
this round are closed, with everything unfinished listed as
[Open residue](WORKPLAN.md#open-residue).

Pre-1.0 research software. The public names exported by `searillion` are
the candidate V1 surface; underscore-prefixed constructors are research
controls with no stability promise. Linux and other POSIX systems only
(the measurement helper uses the `resource` module).

**Most important results so far:**

1. The apparent first total-function scale limit was largely a **variable
   ordering artifact** ([R2](RESEARCH.md#r2--ordering-reverses-the-apparent-function-family-knee)).
2. Changing **when variables are eliminated** moved exact composition's
   bounded frontier from n=5→6 to n=9→10
   ([R13](RESEARCH.md#r13--github-actions-confirms-r12-row-elimination-becomes-default)).
3. [L001](labbook/L001-bijection-composition.md) explains why n=8
   bijection composition can cost more than much larger total-function
   families: cross-row constraints preserve expensive intermediate state.

These are **workload- and backend-qualified** findings, not guarantees
of favorable asymptotic complexity. Start with the [experiment register](LABBOOK.md)
for each experiment's question, evidence level, and significance, and
read [docs/FINDINGS.md](docs/FINDINGS.md) for the consolidated findings,
negative results, and limits.

Results depend on the Graphillion version, the Python version, and the CI
runner. The versions treated as current are declared in one file,
[`.cohere/indexical.json`](.cohere/indexical.json); a scheduled workflow
re-measures the frontiers and appends to a
[ledger](experiments/ledger/indexical.jsonl), from which a section of the
findings is generated.

## License

No license has been selected yet.

That is an open owner decision, recorded as `undecided` in
[`.cohere/release.json`](.cohere/release.json) together with the delivery
channel. Until it is made, the repository is publicly readable but grants
no license to use, copy, modify, or redistribute the code, and the
release workflow's final gate fails by design. See [RELEASE.md](RELEASE.md).
