"""Regression gate for the demo storyboard (rc1 contract, section 2a).

Replays every scene and checks `expect`; checks that every `defended_by`
test exists and is part of the CI gate; fails if a scene has no defending
test; and holds the README feature list and the storyboard to the same set
of scenes. What is not in the storyboard is not claimed.
"""

import ast
import importlib.util
import inspect
import json
import re
from pathlib import Path

import pytest

import searillion
from searillion import measurement

ROOT = Path(__file__).resolve().parents[1]
BOARD = json.loads((ROOT / "demo" / "storyboard.json").read_text(encoding="utf-8"))
SCENES = BOARD["scenes"]


def load_runner():
    spec = importlib.util.spec_from_file_location("demo_run", ROOT / "demo" / "run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RUNNER = load_runner()


@pytest.fixture(scope="module")
def replayed():
    return {scene["id"]: RUNNER.run_scene(scene) for scene in SCENES}


def test_storyboard_schema_and_shape():
    assert BOARD["schema"] == "cohere/demo-storyboard@1"
    assert BOARD["title"]
    ids = [scene["id"] for scene in SCENES]
    assert len(ids) == len(set(ids)), "scene ids must be unique"
    for scene in SCENES:
        assert set(scene) == {"id", "narration", "action", "expect", "defended_by"}
        assert scene["narration"].strip()
        assert scene["action"]["kind"] == "command"
        assert scene["action"]["argv"][:2] == ["python", "demo/scenes.py"]
        assert scene["expect"]["exit_code"] == 0
        assert scene["expect"]["stdout"], f"{scene['id']} expects no output"


@pytest.mark.parametrize("scene", SCENES, ids=lambda scene: scene["id"])
def test_scene_replays_to_its_expected_output(scene, replayed):
    code, stdout = replayed[scene["id"]]
    assert RUNNER.check_scene(scene, code, stdout) == []


def test_committed_demo_artifacts_are_current(replayed):
    results = [(scene, *replayed[scene["id"]]) for scene in SCENES]
    for name, text in RUNNER.artifacts(BOARD, results).items():
        path = ROOT / "demo" / "out" / name
        assert path.is_file(), f"demo/out/{name} missing; run python demo/run.py"
        assert path.read_text(encoding="utf-8") == text, (
            f"demo/out/{name} is stale; run python demo/run.py"
        )


def test_every_scene_script_entry_is_in_the_storyboard():
    spec = importlib.util.spec_from_file_location("scenes", ROOT / "demo" / "scenes.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert list(module.SCENES) == [scene["id"] for scene in SCENES]
    for scene in SCENES:
        assert scene["action"]["argv"] == ["python", "demo/scenes.py", scene["id"]]


def defined_tests(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return {
        node.name for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    }


@pytest.mark.parametrize("scene", SCENES, ids=lambda scene: scene["id"])
def test_scene_is_defended_by_existing_collected_tests(scene):
    assert scene["defended_by"], f"scene {scene['id']} has no defending test"
    for test_id in scene["defended_by"]:
        file_name, _, function = test_id.partition("::")
        path = ROOT / file_name
        assert function, f"{test_id} must be a pytest node id"
        assert path.parent == ROOT / "tests" and path.name.startswith("test_"), (
            f"{test_id} is outside the collected tests/ directory"
        )
        assert path.is_file(), f"{test_id}: file does not exist"
        assert function in defined_tests(path), f"{test_id}: no such test function"
        assert path.name != "test_demo.py", "a scene cannot be defended by this gate itself"


def test_defending_tests_are_part_of_the_ci_gate():
    """The tests above are collected by the pytest run that gates shipment."""
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert 'testpaths = ["tests"]' in pyproject

    gates = (ROOT / "scripts" / "gates.sh").read_text(encoding="utf-8")
    pytest_lines = [line.strip() for line in gates.splitlines()
                    if "pytest" in line and not line.strip().startswith(("#", "echo"))]
    assert pytest_lines == ["python -m pytest -q"], (
        "the gate must run the whole suite: no -k, --deselect, --ignore, or path filter"
    )
    assert "python demo/run.py --check" in gates

    ordinary = (ROOT / ".github" / "workflows" / "phase0.yml").read_text(encoding="utf-8")
    assert "pull_request:" in ordinary and "push:" in ordinary
    assert "run: bash scripts/gates.sh" in ordinary
    assert "continue-on-error" not in ordinary

    release = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    assert "run: bash scripts/gates.sh" in release
    gates_at = release.index("bash scripts/gates.sh")
    owner_at = release.index("python3 scripts/license_gate.py")
    assert gates_at < owner_at and "needs: gates" in release, (
        "every technical gate must run before the owner-decision job"
    )


def test_readme_feature_list_and_storyboard_name_the_same_scenes():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    match = re.search(r"## Implemented feature set\n(.*?)\n## ", readme, re.S)
    assert match, "README needs an '## Implemented feature set' section"
    claimed = re.findall(r"scene `([a-z0-9-]+)`", match.group(1))
    assert claimed == [scene["id"] for scene in SCENES], (
        "README feature claims and demo/storyboard.json must list the same scenes, "
        "in the same order: cut the claim or add the scene and its tests"
    )


def public_surface() -> list[str]:
    names = {"measure", "write_jsonl"}
    classes = [getattr(searillion, name) for name in searillion.__all__]
    classes.append(measurement.Measurement)
    for cls in classes:
        for name, member in vars(cls).items():
            if name.startswith("_"):
                continue
            if inspect.isfunction(member) or isinstance(member, property):
                names.add(name)
    return sorted(names)


def test_demo_exercises_the_whole_public_surface():
    """Full feature set: every public method and property appears in a scene."""
    source = (ROOT / "demo" / "scenes.py").read_text(encoding="utf-8")
    missing = [name for name in public_surface()
               if not re.search(rf"(\.|\b){re.escape(name)}\b", source)]
    assert missing == [], f"public API not shown in any demo scene: {missing}"
    for operator in (" | ", " & ", " - ", "len(", "not ("):
        assert operator in source, f"family operator {operator!r} is not demonstrated"
