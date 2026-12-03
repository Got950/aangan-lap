"""G-pre: run before every paste to a platform. Exit 0 required.

    python preflight.py

Steps: lint (incl. leak n-gram + gender) -> render bolna/retell -> format_map with every bindings/*.json
-> welcome lines format_map + neutral-gender lint -> anchors file sanity -> print sha256 + tokens.
"""
from __future__ import annotations

import json
import sys

from lint_hi_gender import violations
from lint_prompt import LEAK_DIRS, lint
from promptlib import HERE, DictWithMissing, load_anchors, load_prompt, sha256
from render_prompt import OUT, render


def main() -> int:
    src = load_prompt()
    errors = 0
    issues = lint(src, LEAK_DIRS)
    for i in issues:
        if i["sev"] != "info":
            print(f"lint {i['sev']:5} {i['rule']:10} {i['msg']}")
        else:
            print(f"lint info  {i['rule']:10} {i['msg']}")
        errors += i["sev"] == "error"

    OUT.mkdir(exist_ok=True)
    bolna = render(src, "bolna")
    retell = render(src, "retell")
    (OUT / "prompt_bolna.txt").write_text(bolna, encoding="utf-8", newline="\n")
    (OUT / "prompt_retell.txt").write_text(retell, encoding="utf-8", newline="\n")

    for b in sorted((HERE / "bindings").glob("*.json")):
        data = json.loads(b.read_text(encoding="utf-8"))
        try:
            text = bolna.format_map(DictWithMissing(data))
        except Exception as e:  # noqa: BLE001
            print(f"bind {b.name}: FORMAT_MAP ERROR {e!r}")
            errors += 1
            continue
        (OUT / f"prompt_sim_{b.stem}.txt").write_text(text, encoding="utf-8", newline="\n")
        print(f"bind {b.name}: ok")

    exp = json.loads((HERE / "agent_config_expected.json").read_text(encoding="utf-8"))
    for lang, w in exp["welcome"].items():
        w.format_map(DictWithMissing({}))
        if lang == "HI" and violations(w, "neutral"):
            print(f"welcome HI: gendered first-person form {violations(w, 'neutral')}")
            errors += 1
        if "customer_name" in w:
            print(f"welcome {lang}: must not use customer_name (A-26)")
            errors += 1

    anchors = load_anchors()
    if len(anchors) != 12:
        print(f"anchors: expected 12 exits, got {len(anchors)}")
        errors += 1

    print(f"prompt_bolna.txt  sha256={sha256(bolna)}")
    print(f"prompt_retell.txt sha256={sha256(retell)}")
    print(f"-- preflight {'FAIL' if errors else 'PASS'} ({errors} error(s))")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
