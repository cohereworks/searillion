#!/usr/bin/env python3
"""Replay demo/storyboard.json deterministically and emit the demo artifacts.

    python demo/run.py            # replay every scene, check `expect`, rewrite demo/out/
    python demo/run.py --check    # replay, check `expect`, and fail if demo/out/ is stale
    python demo/run.py --record   # maintenance: rewrite each scene's `expect` from a replay

Artifacts (all text, all byte-reproducible, standard library only):

    demo/out/transcript.txt   narration + command + output for every scene
    demo/out/demo.cast        asciicast v2 terminal recording with synthetic timing
    demo/out/demo.svg         self-playing narrated animation (captions, no audio)

Scene timing is derived from the narration length, never from the wall
clock, so the artifacts do not change between machines.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import textwrap
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORYBOARD = ROOT / "demo" / "storyboard.json"
OUT = ROOT / "demo" / "out"
SCHEMA = "cohere/demo-storyboard@1"
WORDS_PER_SECOND = 2.6
MIN_SCENE_SECONDS = 5.0


def load() -> dict:
    return json.loads(STORYBOARD.read_text(encoding="utf-8"))


def scene_tenths(scene: dict) -> int:
    """Scene length in tenths of a second, as an integer.

    Integer arithmetic keeps the artifacts byte-identical across Python
    versions (float `sum` changed its rounding in Python 3.12).
    """
    words = len(scene["narration"].split())
    return max(int(MIN_SCENE_SECONDS * 10), round(words * 10 / WORDS_PER_SECOND) + 15)


def scene_seconds(scene: dict) -> float:
    return scene_tenths(scene) / 10


def display_command(scene: dict) -> str:
    return " ".join(scene["action"]["argv"])


def run_scene(scene: dict) -> tuple[int, str]:
    action = scene["action"]
    if action["kind"] != "command":
        raise ValueError(f"scene {scene['id']}: only command actions exist here")
    argv = [sys.executable if a == "python" else a for a in action["argv"]]
    env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
    done = subprocess.run(
        argv, cwd=ROOT, env=env, capture_output=True, text=True, timeout=120
    )
    if done.returncode != 0 and done.stderr:
        sys.stderr.write(done.stderr)
    return done.returncode, done.stdout


def check_scene(scene: dict, code: int, stdout: str) -> list[str]:
    expect = scene["expect"]
    problems = []
    if code != expect["exit_code"]:
        problems.append(f"exit code {code}, expected {expect['exit_code']}")
    lines = stdout.splitlines()
    if lines != expect["stdout"]:
        problems.append(
            "stdout differs from expect:\n"
            + "\n".join(f"    got      {line}" for line in lines)
            + "\n"
            + "\n".join(f"    expected {line}" for line in expect["stdout"])
        )
    return problems


def replay(board: dict) -> tuple[list[tuple[dict, int, str]], list[str]]:
    results, problems = [], []
    for scene in board["scenes"]:
        code, stdout = run_scene(scene)
        results.append((scene, code, stdout))
        for problem in check_scene(scene, code, stdout):
            problems.append(f"scene {scene['id']}: {problem}")
    return results, problems


def render_transcript(board: dict, results) -> str:
    parts = [board["title"], "=" * len(board["title"]), ""]
    for index, (scene, _code, stdout) in enumerate(results, start=1):
        parts.append(f"## Scene {index}: {scene['id']}")
        parts.append("")
        parts.extend(textwrap.wrap("NARRATION: " + scene["narration"], 88))
        parts.append("")
        parts.append(f"$ {display_command(scene)}")
        parts.extend(stdout.splitlines())
        parts.append("")
        parts.append("defended by:")
        parts.extend(f"  {test}" for test in scene["defended_by"])
        parts.append("")
    return "\n".join(parts)


def render_cast(board: dict, results) -> str:
    width, height = 110, 30
    header = {
        "version": 2, "width": width, "height": height,
        "title": board["title"], "env": {"TERM": "xterm-256color", "SHELL": "/bin/sh"},
    }
    events, tenths = [], 0
    for scene, _code, stdout in results:
        clock = tenths / 10
        events.append([round(clock, 3), "o", "\u001b[2J\u001b[H"])
        caption = "\r\n".join("# " + line for line in textwrap.wrap(scene["narration"], 100))
        events.append([round(clock + 0.1, 3), "o", f"\u001b[36m{caption}\u001b[0m\r\n\r\n"])
        events.append([round(clock + 0.6, 3), "o", f"$ {display_command(scene)}\r\n"])
        events.append([round(clock + 1.2, 3), "o", stdout.replace("\n", "\r\n")])
        tenths += scene_tenths(scene)
    events.append([tenths / 10, "o", "\r\n"])
    lines = [json.dumps(header, sort_keys=True)]
    lines.extend(json.dumps(event, ensure_ascii=True) for event in events)
    return "\n".join(lines) + "\n"


def render_svg(board: dict, results) -> str:
    """A looping animation: one terminal frame per scene, narration as caption."""
    width, height = 1280, 720
    durations = [scene_tenths(scene) for scene, _c, _o in results]
    total_tenths = sum(durations)
    total = total_tenths / 10
    css = [
        "svg{font-family:'DejaVu Sans Mono','Menlo','Consolas',monospace}",
        ".bg{fill:#0f1419}.bar{fill:#1c2530}.term{fill:#e6e1cf;font-size:15px}",
        ".cmd{fill:#b8cc52;font-size:15px}.title{fill:#8a9199;font-size:14px}",
        ".cap{fill:#ffffff;font-size:17px;font-family:'DejaVu Sans','Helvetica','Arial',sans-serif}",
        ".capbg{fill:#14304a}.scene{opacity:0}",
        ".prog{fill:#36a3d9;transform-origin:0 0;"
        f"animation:prog {total}s linear infinite}}",
        "@keyframes prog{from{transform:scaleX(0)}to{transform:scaleX(1)}}",
    ]
    body, start = [], 0
    for index, ((scene, _code, stdout), duration) in enumerate(zip(results, durations)):
        p0 = 100 * start / total_tenths
        p1 = 100 * (start + duration) / total_tenths
        eps = 0.01
        frames = []
        if p0 > 0:
            frames.append(f"0%,{max(p0 - eps, 0):.3f}%{{opacity:0}}")
        frames.append(f"{p0:.3f}%,{min(p1 - eps, 100):.3f}%{{opacity:1}}")
        if p1 < 100:
            frames.append(f"{p1:.3f}%,100%{{opacity:0}}")
        css.append(f"@keyframes s{index}{{{''.join(frames)}}}")
        css.append(f"#s{index}{{animation:s{index} {total}s step-end infinite}}")
        group = [f'<g id="s{index}" class="scene">']
        group.append(
            f'<text class="title" x="24" y="30">Scene {index + 1} of {len(results)}'
            f" · {escape(scene['id'])}</text>"
        )
        y = 76
        group.append(f'<text class="cmd" x="24" y="{y}" xml:space="preserve">'
                     f"$ {escape(display_command(scene))}</text>")
        for line in stdout.splitlines():
            y += 22
            shown = line if len(line) <= 132 else line[:129] + "..."
            group.append(f'<text class="term" x="24" y="{y}" xml:space="preserve">'
                         f"{escape(shown)}</text>")
        caption = textwrap.wrap(scene["narration"], 118)
        cap_height = 26 * len(caption) + 28
        top = height - 14 - cap_height
        group.append(f'<rect class="capbg" x="0" y="{top}" width="{width}" '
                     f'height="{cap_height}"/>')
        for row, line in enumerate(caption):
            group.append(f'<text class="cap" x="24" y="{top + 32 + 26 * row}">'
                         f"{escape(line)}</text>")
        group.append("</g>")
        body.append("\n".join(group))
        start += duration
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img">',
        f"<title>{escape(board['title'])}</title>",
        "<style>" + "".join(css) + "</style>",
        f'<rect class="bg" width="{width}" height="{height}"/>',
        f'<rect class="bar" width="{width}" height="46"/>',
        *body,
        f'<rect class="prog" x="0" y="{height - 6}" width="{width}" height="6"/>',
        "</svg>",
    ]) + "\n"


def artifacts(board: dict, results) -> dict[str, str]:
    return {
        "transcript.txt": render_transcript(board, results),
        "demo.cast": render_cast(board, results),
        "demo.svg": render_svg(board, results),
    }


def main(argv: list[str]) -> int:
    board = load()
    if board.get("schema") != SCHEMA:
        print(f"storyboard schema must be {SCHEMA}", file=sys.stderr)
        return 1
    if "--record" in argv:
        for scene in board["scenes"]:
            code, stdout = run_scene(scene)
            scene["expect"] = {"exit_code": code, "stdout": stdout.splitlines()}
        STORYBOARD.write_text(
            json.dumps(board, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"recorded expect for {len(board['scenes'])} scenes")
        return 0
    results, problems = replay(board)
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        return 1
    built = artifacts(board, results)
    if "--check" in argv:
        stale = [
            name for name, text in built.items()
            if not (OUT / name).is_file()
            or (OUT / name).read_text(encoding="utf-8") != text
        ]
        if stale:
            print("stale demo artifacts (run python demo/run.py): "
                  + ", ".join(stale), file=sys.stderr)
            return 1
        print(f"demo: {len(results)} scenes replayed, expect matched, artifacts current")
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in built.items():
        (OUT / name).write_text(text, encoding="utf-8")
    seconds = sum(scene_tenths(scene) for scene, _c, _o in results) / 10
    print(f"demo: {len(results)} scenes replayed, expect matched; "
          f"wrote {', '.join(sorted(built))} ({seconds:.0f} s of narration)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
