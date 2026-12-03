"""Render work/SYSTEM_PROMPT.md (canonical double-brace placeholders) for a target platform.

    python render_prompt.py --target bolna            -> rendered/prompt_bolna.txt   (single-brace, format_map-ready)
    python render_prompt.py --target retell           -> rendered/prompt_retell.txt  (double-brace dynamic variables)
    python render_prompt.py --target sim --bind bindings/HI-F.json -> rendered/prompt_sim_HI-F.txt

Prints sha256 of each rendered file (G-pin: record it per live call in LINKS.md).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from promptlib import (HERE, PLACEHOLDER_RX, VARS, DictWithMissing, load_prompt,
                       sha256, strip_comments)

OUT = HERE / "rendered"


class RenderError(Exception):
    pass


def _check_braces(src: str) -> None:
    rest = PLACEHOLDER_RX.sub("", src)
    if "{" in rest or "}" in rest:
        line = next(i for i, l in enumerate(rest.splitlines(), 1) if "{" in l or "}" in l)
        raise RenderError(f"stray brace outside placeholder near line {line}")
    unknown = sorted({m.group(1) for m in PLACEHOLDER_RX.finditer(src)} - set(VARS))
    if unknown:
        raise RenderError(f"unknown placeholders: {unknown}")


def render(src: str, target: str, bind: dict | None = None) -> str:
    src = strip_comments(src)
    _check_braces(src)
    if target == "bolna":
        out = PLACEHOLDER_RX.sub(lambda m: "{" + m.group(1) + "}", src)
        # Bolna: prompt.format_map(DictWithMissing(recipient_data)) must not raise
        out.format_map(DictWithMissing({k: "x" for k in VARS}))
        out.format_map(DictWithMissing({}))
        return out
    if target == "retell":
        return PLACEHOLDER_RX.sub(lambda m: "{{" + m.group(1) + "}}", src)
    if target == "sim":
        bind = bind or {}
        return PLACEHOLDER_RX.sub(lambda m: str(bind.get(m.group(1), "")), src)
    raise RenderError(f"unknown target {target}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True, choices=["bolna", "retell", "sim", "all"])
    ap.add_argument("--bind", help="JSON bindings file (sim target)")
    a = ap.parse_args(argv)
    src = load_prompt()
    OUT.mkdir(exist_ok=True)
    targets = ["bolna", "retell"] if a.target == "all" else [a.target]
    for t in targets:
        bind = json.loads(Path(a.bind).read_text(encoding="utf-8")) if a.bind else None
        try:
            text = render(src, t, bind)
        except RenderError as e:
            print(f"render {t}: ERROR {e}")
            return 1
        name = f"prompt_{t}.txt" if t != "sim" else f"prompt_sim_{Path(a.bind).stem if a.bind else 'empty'}.txt"
        (OUT / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"{name}  sha256={sha256(text)}  chars={len(text)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
