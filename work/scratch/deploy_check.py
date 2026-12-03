"""G-cfg: diff an exported (or hand-copied) Bolna agent JSON against agent_config_expected.json.

    python deploy_check.py --deployment AGT-HI-F path/to/exported_agent.json

Missing keys -> WARN (hosted UI may not expose them; record in PLATFORM_VERIFY.md).
Wrong values -> FAIL (exit 1). Also checks the pasted prompt hash against rendered/prompt_bolna.txt
when the export contains the system prompt.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from promptlib import HERE, sha256

EXPECTED = json.loads((HERE / "agent_config_expected.json").read_text(encoding="utf-8"))


def flatten(obj, prefix=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from flatten(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from flatten(v, f"{prefix}[{i}]")
    else:
        yield prefix, obj


def find(flat: dict, suffix: str):
    """Exact dotted-suffix match; else the API shape where config sits one level deeper
    (e.g. llm_agent.temperature -> ...llm_agent.llm_config.temperature)."""
    hits = [(k, v) for k, v in flat.items() if k == suffix or k.endswith("." + suffix)]
    if hits:
        return hits
    head, _, leaf = suffix.rpartition(".")
    return [(k, v) for k, v in flat.items()
            if k.endswith("." + leaf) and (not head or ("." + head + ".") in ("." + k))]


def check(agent: dict, deployment: str) -> tuple[list, list]:
    flat = dict(flatten(agent))
    fails, warns = [], []
    want = dict(EXPECTED["common"])
    want.update({k: v for k, v in EXPECTED["deployments"][deployment].items() if not k.startswith("_")})
    for key, val in want.items():
        hits = find(flat, key)
        if not hits:
            warns.append(f"missing {key} (expected {val!r})")
            continue
        for k, got in hits:
            lo = EXPECTED["min"].get(key)
            if lo is not None and isinstance(got, (int, float)):
                if got < lo:
                    fails.append(f"{k} = {got!r} < min {lo!r}")
            elif str(got).lower() != str(val).lower():
                fails.append(f"{k} = {got!r}, expected {val!r}")
    rendered = HERE / "rendered" / "prompt_bolna.txt"
    prompts = [v for k, v in flat.items()
               if k.endswith("prompt") and isinstance(v, str) and len(v) > 2000]
    if prompts and rendered.exists():
        ok = {sha256(rendered.read_text(encoding="utf-8"))}
        deployed = HERE / "rendered" / f"deployed_{deployment}.txt"  # template + binding (bolna_api.py)
        if deployed.exists():
            ok.add(sha256(deployed.read_text(encoding="utf-8")))
        if all(sha256(p.replace("\r\n", "\n")) not in ok for p in prompts):
            fails.append("system prompt on platform differs from rendered/prompt_bolna.txt (re-paste or re-render)")
    return fails, warns


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--deployment", required=True, choices=sorted(EXPECTED["deployments"]))
    ap.add_argument("export")
    a = ap.parse_args(argv)
    fails, warns = check(json.loads(Path(a.export).read_text(encoding="utf-8")), a.deployment)
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)
    print(f"-- {len(fails)} fail, {len(warns)} warn")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
