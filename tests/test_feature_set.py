"""Defending tests for demonstrated features that had no dedicated test.

The demo storyboard (demo/storyboard.json) may only show behavior that a
gating test defends. These tests close the gaps found while writing it.
"""

from math import factorial

import json

import pytest

from searillion import Carrier, RelationUniverse, RelationWorkspace
from searillion.measurement import measure, write_jsonl


def test_carrier_preserves_name_and_element_order():
    carrier = Carrier("A", ["a0", "a1", "a2"])
    assert carrier.name == "A"
    assert carrier.elements == ("a0", "a1", "a2")


def test_family_difference_and_truthiness():
    u = RelationUniverse(Carrier("A", ["a0", "a1"]), Carrier("B", ["b0", "b1"]))
    everything = u.all()
    with_pair = everything.including(("a0", "b0"))
    assert (everything - with_pair).count() == 8
    assert set((everything - with_pair).relations()) == set(
        everything.excluding(("a0", "b0")).relations()
    )
    assert (u.exactly(2) - with_pair).count() == 3
    assert not (with_pair & everything.excluding(("a0", "b0")))
    assert with_pair


def test_bijections_are_a_subfamily_of_functions():
    u = RelationUniverse(Carrier("A", range(3)), Carrier("B", range(3)))
    assert (u.bijections() - u.functions()).count() == 0
    assert (u.functions() - u.bijections()).count() == 27 - 6


def test_large_structured_counts_match_closed_forms_without_enumeration():
    u = RelationUniverse(
        Carrier("A", range(10)), Carrier("B", range(10)), traversal="as-is"
    )
    assert u.functions().count() == 10 ** 10
    u = RelationUniverse(Carrier("A", range(16)), Carrier("B", range(16)))
    assert u.bijections().count() == factorial(16)


def test_joint_product_count_exceeds_any_enumerable_size():
    a, b, c = (Carrier(name, range(12)) for name in "ABC")
    ws = RelationWorkspace()
    r = ws.relation("R", a, b)
    s = ws.relation("S", b, c)
    ws.compile()
    assert ws.product(r.functions(), s.functions()).count() == 12 ** 24


def test_all_composition_constructors_and_default_build_the_same_family():
    a, b, c = (Carrier(name, range(3)) for name in "ABC")
    ws = RelationWorkspace()
    r, s, t = ws.relation("R", a, b), ws.relation("S", b, c), ws.relation("T", a, c)
    ws.compile()
    r_family, s_family = r.functions(), s.functions()
    filtered = ws._composition_joint(r_family, s_family, t).project_to(t)
    grafted = ws._composition_joint_graft(r_family, s_family, t).project_to(t)
    rows = ws._composition_joint_graft_rows(r_family, s_family, t).project_to(t)
    default = ws.compose(r_family, s_family, t)
    assert filtered._graphset == grafted._graphset == rows._graphset
    assert default._graphset == rows._graphset == t.functions()._graphset
    assert default.count() == 27


def test_composition_family_equality_oracles_at_n6():
    n = 6
    a, b, c = (Carrier(name, range(n)) for name in "ABC")
    ws = RelationWorkspace()
    r, s, t = ws.relation("R", a, b), ws.relation("S", b, c), ws.relation("T", a, c)
    ws.compile()
    functions = ws.compose(r.functions(), s.functions(), t)
    assert functions.count() == n ** n
    assert functions._graphset == t.functions()._graphset
    bijections = ws.compose(r.bijections(), s.bijections(), t)
    assert bijections.count() == factorial(n)
    assert bijections._graphset == t.bijections()._graphset


def test_product_rejects_the_same_signature_twice_with_reason():
    a, b = Carrier("A", [0, 1]), Carrier("B", [0, 1])
    ws = RelationWorkspace()
    r = ws.relation("R", a, b)
    ws.compile()
    with pytest.raises(ValueError, match="disjoint relation signatures"):
        ws.product(r.all(), r.all())


def test_empty_family_and_small_len_on_universe_and_signature():
    u = RelationUniverse(Carrier("A", [0, 1]), Carrier("B", [0, 1]))
    assert u.empty_family().count() == 0
    assert not u.empty_family()
    assert len(u.exactly(2)) == 6
    assert u.exactly(5).count() == 0

    ws = RelationWorkspace()
    r = ws.relation("R", Carrier("A", [0, 1]), Carrier("B", ["x", "y"]))
    s = ws.relation("S", Carrier("C", [0]), Carrier("D", [0]))
    ws.compile()
    assert [sig.name for sig in ws.signatures] == ["R", "S"]
    assert r.relation_count == 16 and s.relation_count == 2
    assert r.empty_family().count() == 0
    assert len(ws.product(r.exactly(1), s.all())) == 8
    assert not ws.product(r.empty_family(), s.all())


def test_measurement_rows_serialize_to_jsonl(tmp_path):
    row = measure("answer", lambda: 42, n=4, seed=None)
    decoded = json.loads(row.to_json())
    assert decoded["name"] == "answer" and decoded["result"] == 42
    assert decoded["metadata"] == {"n": 4, "seed": None}
    for field in ("wall_seconds", "cpu_seconds", "peak_rss_kib", "python",
                  "platform", "graphillion"):
        assert field in decoded
    assert decoded["peak_rss_kib"] > 0

    path = tmp_path / "nested" / "rows.jsonl"
    write_jsonl(str(path), [row, row])
    lines = path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2 and json.loads(lines[1])["result"] == 42
