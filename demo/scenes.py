#!/usr/bin/env python3
"""Deterministic demo scenes for the Searillion engine.

Each scene exercises one implemented capability through the public API and
prints only values that are identical on every supported Python/Graphillion
combination: exact counts, sorted relations, and raised error types. No
timings are printed, so the transcript is replayable byte for byte.

    python demo/scenes.py --list
    python demo/scenes.py <scene-id>
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from math import comb, factorial

from searillion import Carrier, RelationUniverse, RelationWorkspace
from searillion.measurement import measure, write_jsonl
from searillion.workspace import JointFamily


def show(relation) -> str:
    return "{" + ", ".join(f"{a}->{b}" for a, b in sorted(relation)) + "}"


def show_family(family) -> list[str]:
    return sorted(show(r) for r in family.relations())


def explicit_compose(r_relation, s_relation):
    """Brute-force oracle: S after R, by the definition, one pair at a time."""
    return frozenset(
        (a, c) for a, b1 in r_relation for b2, c in s_relation if b1 == b2
    )


def carriers() -> None:
    a = Carrier("A", ["a0", "a1", "a2"])
    print(f"Carrier {a.name} with elements {list(a.elements)}")
    try:
        Carrier("bad", ["x", "x"])
    except ValueError as error:
        print(f"duplicate elements rejected: ValueError: {error}")


def relation_families() -> None:
    u = RelationUniverse(Carrier("A", ["a0", "a1"]), Carrier("B", ["b0", "b1"]))
    print(f"atoms in A x B: {u.atom_count}")
    print(f"all relations (the power set of A x B): {u.all().count()}"
          f"  (2^atoms = {u.relation_count})")
    print(f"empty family: {u.empty_family().count()} relations; "
          f"len() works on small families: {len(u.exactly(2))}")
    for k in range(u.atom_count + 1):
        print(f"relations with exactly {k} pairs: {u.exactly(k).count()}"
              f"  (binomial oracle {comb(u.atom_count, k)})")
    family = u.explicit([[], [("a0", "b0")], [("a0", "b1"), ("a1", "b0")]])
    print("explicit family round trip:")
    for line in show_family(family):
        print(f"  {line}")


def set_algebra() -> None:
    u = RelationUniverse(Carrier("A", ["a0", "a1"]), Carrier("B", ["b0", "b1"]))
    everything = u.all()
    with_pair = everything.including(("a0", "b0"))
    without_pair = everything.excluding(("a0", "b0"))
    print(f"including a0->b0: {with_pair.count()}")
    print(f"excluding a0->b0: {without_pair.count()}")
    print(f"union: {(with_pair | without_pair).count()}")
    print(f"intersection: {(with_pair & without_pair).count()}")
    print(f"difference all - including: {(everything - with_pair).count()}")
    two = u.exactly(2)
    print(f"exactly-2 minus those including a0->b0: {(two - with_pair).count()}")
    print(f"empty family is falsy: {not (with_pair & without_pair)}")


def structured_families() -> None:
    u = RelationUniverse(Carrier("A", range(3)), Carrier("B", range(3)))
    functions = u.functions()
    bijections = u.bijections()
    print(f"total functions 3 -> 3: {functions.count()}  (oracle 3^3 = {3 ** 3})")
    print(f"bijections 3 <-> 3: {bijections.count()}  (oracle 3! = {factorial(3)})")
    for line in show_family(bijections):
        print(f"  {line}")
    print(f"every bijection is a function: {(bijections - functions).count() == 0}")
    rectangular = RelationUniverse(Carrier("A", range(2)), Carrier("B", range(3)))
    print(f"bijections 2 <-> 3: {rectangular.bijections().count()}")


def counting() -> None:
    u = RelationUniverse(Carrier("A", range(8)), Carrier("B", range(8)))
    everything = u.all()
    print(f"all relations on 8 x 8: {everything.count()}  (oracle 2^64 = {1 << 64})")
    try:
        len(everything)
    except OverflowError:
        print("len() refuses the same family: OverflowError; count() is exact")
    u = RelationUniverse(
        Carrier("A", range(10)), Carrier("B", range(10)), traversal="as-is"
    )
    print(f"total functions 10 -> 10: {u.functions().count()}"
          f"  (oracle 10^10 = {10 ** 10})")
    u = RelationUniverse(Carrier("A", range(16)), Carrier("B", range(16)))
    print(f"bijections 16 <-> 16: {u.bijections().count()}"
          f"  (oracle 16! = {factorial(16)})")
    print("no member of these families was enumerated")


def universe_guard() -> None:
    old = RelationUniverse(Carrier("A", range(2)), Carrier("B", range(2)))
    old_family = old.all()
    print(f"2 x 2 universe: {old_family.count()} relations")
    new = RelationUniverse(Carrier("X", range(3)), Carrier("Y", range(3)))
    print(f"3 x 3 universe replaces the backend universe: {new.all().count()} relations")
    try:
        old_family.count()
    except RuntimeError as error:
        print(f"stale 2 x 2 family refuses to answer: RuntimeError: {str(error)[:28]}")


def workspace() -> None:
    a, b, c = Carrier("A", [0, 1]), Carrier("B", ["x", "y"]), Carrier("C", [False, True])
    ws = RelationWorkspace()
    r = ws.relation("R", a, b)
    s = ws.relation("S", b, c)
    ws.compile()
    print(f"signatures: {[sig.name for sig in ws.signatures]}")
    print(f"workspace atoms: {ws.atom_count} (R: {r.atom_count}, S: {s.atom_count})")
    print(f"possible R relations: {r.relation_count}; "
          f"empty R family: {r.empty_family().count()}")
    print(f"R relations: {r.all().count()}, S relations: {s.all().count()}")
    print(f"R functions: {r.functions().count()}, S bijections: {s.bijections().count()}")
    print(f"R still valid after using S: {r.exactly(1).count()}")
    try:
        ws.relation("T", a, c)
    except RuntimeError as error:
        print(f"declaring after compile rejected: RuntimeError: {error}")
    ordered = RelationWorkspace()
    r2 = ordered.relation("R", a, b)
    s2 = ordered.relation("S", b, c)
    interleaved = [
        item
        for pair_r, pair_s in zip(r2._pairs, s2._pairs)
        for item in ((r2, pair_r), (s2, pair_s))
    ]
    ordered.compile(atom_order=interleaved)
    print(f"explicit interleaved atom order, same semantics: "
          f"{r2.functions().count()} functions, {s2.bijections().count()} bijections")


def product() -> None:
    a, b, c = Carrier("A", range(12)), Carrier("B", range(12)), Carrier("C", range(12))
    ws = RelationWorkspace()
    r = ws.relation("R", a, b)
    s = ws.relation("S", b, c)
    ws.compile()
    joint = ws.product(r.functions(), s.functions())
    print(f"functions R: {r.functions().count()}")
    print(f"joint choices (R, S): {joint.count()}")
    print(f"oracle 12^24:         {12 ** 24}")
    small = RelationWorkspace()
    p = small.relation("P", Carrier("A", [0, 1]), Carrier("B", ["x"]))
    q = small.relation("Q", Carrier("B2", ["x"]), Carrier("C", [True]))
    small.compile()
    pairs = small.product(p.exactly(1), q.all())
    print(f"small joint family decodes per signature ({pairs.count()} members):")
    lines = sorted(
        f"  P={show(m['P'])} Q={show(m['Q'])}" for m in pairs.assignments()
    )
    for line in lines:
        print(line)


def projection() -> None:
    a, b, c = Carrier("A", [0, 1]), Carrier("B", ["x", "y"]), Carrier("C", [False, True])
    ws = RelationWorkspace()
    r = ws.relation("R", a, b)
    s = ws.relation("S", b, c)
    ws.compile()
    joint = ws.product(r.functions(), s.all())
    recovered = joint.project_to(r)
    print(f"joint (R function, any S): {joint.count()}")
    print(f"project to R: {recovered.count()}  "
          f"(equals the R factor: {recovered._graphset == r.functions()._graphset})")
    r1, r2 = [(0, "x")], [(1, "y")]
    s1, s2 = [("x", True)], [("y", False)]
    correlated = (
        ws.product(r.explicit([r1]), s.explicit([s1, s2]))
        ._graphset | ws.product(r.explicit([r2]), s.explicit([s1]))._graphset
    )
    correlated = JointFamily(ws, (r, s), correlated)
    print(f"correlated joint family: {correlated.count()} members")
    print(f"exists-S projection to R: {show_family(correlated.project_to(r))}")
    print(f"exists-R projection to S: {show_family(correlated.project_to(s))}")


def composition() -> None:
    a = Carrier("A", ["a0", "a1"])
    b = Carrier("B", ["b0", "b1"])
    c = Carrier("C", ["c0", "c1"])
    ws = RelationWorkspace()
    r, s, t = ws.relation("R", a, b), ws.relation("S", b, c), ws.relation("T", a, c)
    ws.compile()
    r_family, s_family = r.functions(), s.all()
    composed = ws.compose(r_family, s_family, t)
    oracle = {
        explicit_compose(x, y)
        for x in r_family.relations()
        for y in s_family.relations()
    }
    print(f"source pairs (R function, any S): {r_family.count() * s_family.count()}")
    print(f"distinct compositions S after R: {composed.count()}")
    print(f"brute-force oracle agrees: {set(composed.relations()) == oracle}")
    two_witnesses = ws.compose(
        r.explicit([[("a0", "b0"), ("a0", "b1")]]),
        s.explicit([[("b0", "c0"), ("b1", "c0")]]),
        t,
    )
    print(f"two witnesses, one target pair: {show_family(two_witnesses)}")
    no_witness = ws.compose(
        r.explicit([[("a0", "b0")]]), s.explicit([[("b1", "c0")]]), t
    )
    print(f"no witness, empty relation: {show_family(no_witness)}")


def constructors() -> None:
    a, b, c = Carrier("A", range(3)), Carrier("B", range(3)), Carrier("C", range(3))
    ws = RelationWorkspace()
    r, s, t = ws.relation("R", a, b), ws.relation("S", b, c), ws.relation("T", a, c)
    ws.compile()
    r_family, s_family = r.functions(), s.functions()
    filtered = ws._composition_joint(r_family, s_family, t).project_to(t)
    grafted = ws._composition_joint_graft(r_family, s_family, t).project_to(t)
    rows = ws._composition_joint_graft_rows(r_family, s_family, t).project_to(t)
    default = ws.compose(r_family, s_family, t)
    print(f"filter constructor (R9):        {filtered.count()}")
    print(f"graft constructor (R11):        {grafted.count()}")
    print(f"row-elimination constructor (R12): {rows.count()}")
    print(f"all three are the same family: "
          f"{filtered._graphset == grafted._graphset == rows._graphset}")
    print(f"compose() default equals row elimination: "
          f"{default._graphset == rows._graphset}")


def family_oracles() -> None:
    n = 6
    a, b, c = Carrier("A", range(n)), Carrier("B", range(n)), Carrier("C", range(n))
    ws = RelationWorkspace()
    r, s, t = ws.relation("R", a, b), ws.relation("S", b, c), ws.relation("T", a, c)
    ws.compile()
    functions = ws.compose(r.functions(), s.functions(), t)
    print(f"functions after functions, n={n}: {r.functions().count() ** 2} source pairs")
    print(f"  distinct compositions: {functions.count()}  (oracle {n}^{n} = {n ** n})")
    print(f"  equal to independently built T functions: "
          f"{functions._graphset == t.functions()._graphset}")
    bijections = ws.compose(r.bijections(), s.bijections(), t)
    print(f"bijections after bijections, n={n}: {factorial(n) ** 2} source pairs")
    print(f"  distinct compositions: {bijections.count()}  (oracle {n}! = {factorial(n)})")
    print(f"  equal to independently built T bijections: "
          f"{bijections._graphset == t.bijections()._graphset}")


def typing_bounds() -> None:
    a = Carrier("A", [0, 1])
    b = Carrier("B", [0, 1])
    b_lookalike = Carrier("B", [0, 1])
    c = Carrier("C", [0, 1])
    ws = RelationWorkspace()
    r = ws.relation("R", a, b)
    s = ws.relation("S", b_lookalike, c)
    t = ws.relation("T", a, c)
    ws.compile()
    try:
        ws.compose(r.all(), s.all(), t)
    except ValueError as error:
        print(f"look-alike middle carrier rejected: ValueError: {error}")
    try:
        ws.product(r.all(), r.all())
    except ValueError as error:
        print(f"product over one signature twice rejected: ValueError: {error}")
    u1 = RelationUniverse(a, b)
    f1 = u1.all()
    try:
        _ = f1 | RelationUniverse(a, b).all()
    except ValueError as error:
        print(f"algebra across universes rejected: ValueError: {error}")


def measurement() -> None:
    u = RelationUniverse(Carrier("A", range(4)), Carrier("B", range(4)))
    row = measure("count_functions", lambda: u.functions().count(), n=4, seed=None)
    print(f"measurement name: {row.name}")
    print(f"result: {row.result}")
    print(f"metadata: {dict(sorted(row.metadata.items()))}")
    fields = sorted(k for k in vars(row) if k not in ("name", "result", "metadata"))
    print(f"environment fields recorded with every row: {fields}")
    print(f"timings and memory are non-negative: "
          f"{row.wall_seconds >= 0 and row.cpu_seconds >= 0 and row.peak_rss_kib > 0}")
    print(f"one JSON object per row: {sorted(json.loads(row.to_json()))[:3]} ...")
    with tempfile.TemporaryDirectory() as scratch:
        path = os.path.join(scratch, "results", "rows.jsonl")
        write_jsonl(path, [row, row])
        with open(path, encoding="utf-8") as handle:
            print(f"JSONL file written with {len(handle.readlines())} rows")


SCENES = {
    "carriers": carriers,
    "relation-families": relation_families,
    "set-algebra": set_algebra,
    "structured-families": structured_families,
    "counting": counting,
    "universe-guard": universe_guard,
    "workspace": workspace,
    "product": product,
    "projection": projection,
    "composition": composition,
    "constructors": constructors,
    "family-oracles": family_oracles,
    "typing-bounds": typing_bounds,
    "measurement": measurement,
}


def main(argv: list[str]) -> int:
    if argv == ["--list"]:
        print("\n".join(SCENES))
        return 0
    if len(argv) != 1 or argv[0] not in SCENES:
        print(f"usage: scenes.py --list | <{'|'.join(SCENES)}>", file=sys.stderr)
        return 2
    SCENES[argv[0]]()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
