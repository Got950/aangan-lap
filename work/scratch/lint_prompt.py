"""Static lint for work/SYSTEM_PROMPT.md (PLAN §9.2).

    python lint_prompt.py            # human report, exit 1 on any error
    python lint_prompt.py --json     # machine report
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from lint_hi_gender import violations as gender_violations
from promptlib import (PLACEHOLDER_RX, ROOT, VARS, classify_exit, load_anchors,
                       load_prompt, spoken_lines, strip_comments)
from render_prompt import RenderError, render

ACRONYMS = ["LAP", "LTV", "ROI", "NOC", "KYC", "DQ"]
BRANDS = ["home credit", "credvoice", "quickloan", "vaani"]
NOINVENT = [
    r"\d+(?:\.\d+)?\s?(?:%|percent|प्रतिशत)", r"per annum", r"\bp\.a\.", r"\bEMI of\b",
    r"processing fee of", r"\bguarantee", r"\bassured\b", r"₹\s?\d",
]
# required rule text (L-GATE): label -> regex over whole prompt
GATES = {
    "agri": r"agricultural",
    "docs": r"Original documents are not available",
    "cash": r"Income is received in cash",
    "tenure": r"less than 3 years or more than 15 years",
    "cap": r"Loan amount above 75 lakh",
    "transfer": r"Loan transfer, which ends the call",
    "handoff-gate": r"Handoff, only when all are true",
    "no-reask": r"Never ask an answered detail again",
    "backfill": r"Any missing one, ask it now",
}
LEN_LIMIT = {"P07": 60, "P06": 35}
LEN_DEFAULT = 35


def _issues():
    out = []

    def add(rule, sev, msg):
        out.append({"rule": rule, "sev": sev, "msg": msg})

    return out, add


def lint(src: str, leak_dirs: list[Path] | None = None) -> list[dict]:
    issues, add = _issues()
    body = strip_comments(src)

    # L-VAR-01
    present = {m.group(1) for m in PLACEHOLDER_RX.finditer(body)}
    for v in VARS:
        if v not in present:
            add("L-VAR-01", "error", f"placeholder missing: {v}")
    # L-VAR-02 / L-BRACE / L-VAR-03
    for t in ("bolna", "retell", "sim"):
        try:
            render(src, t, {})
        except RenderError as e:
            add("L-BRACE", "error", f"{t}: {e}")
        except (KeyError, ValueError, IndexError) as e:
            add("L-VAR-03", "error", f"{t}: format_map failed: {e!r}")

    # L-BRAND
    low = body.lower()
    for b in BRANDS:
        if b in low:
            add("L-BRAND", "error", f"foreign brand string: {b}")

    # L-GATE
    for name, rx in GATES.items():
        if not re.search(rx, body):
            add("L-GATE", "error", f"gate text missing: {name}")

    lines = spoken_lines(body)
    anchors = load_anchors()

    for sl in lines:
        t = PLACEHOLDER_RX.sub("X", sl.text)
        where = f"line {sl.lineno} ({sl.section} {sl.tag})"
        # L-TTS
        if re.search(r"[*_#`\[\]()\"“”<>|]", t):
            add("L-TTS-01", "error", f"{where}: markup/bracket/quote char")
        if re.search(r"(?<!\d):|\s[—–-]\s|—", t):
            add("L-TTS-02", "error", f"{where}: colon or dash separator")
        if re.search(r"[₹%/]", t):
            add("L-TTS-03", "error", f"{where}: symbol ₹ % /")
        if re.search(r"\d,\d{2,3}", t):
            add("L-TTS-04", "error", f"{where}: grouped numeral")
        for ac in ACRONYMS:
            if re.search(rf"\b{ac}\b", t):
                add("L-TTS-05", "error", f"{where}: spoken acronym {ac}")
        if re.search(r"[\U0001F300-\U0001FAFF☀-➿]", t):
            add("L-TTS-01", "error", f"{where}: emoji")
        # L-NOINVENT
        for rx in NOINVENT:
            if re.search(rx, t, re.I):
                add("L-NOINVENT", "error", f"{where}: matches {rx}")
        # L-LEN
        words = len(t.split())
        limit = LEN_LIMIT.get(sl.section, LEN_DEFAULT)
        if words > limit:
            add("L-LEN", "warn", f"{where}: {words} words > {limit}")
        # L-ANCHOR (per line)
        hits = classify_exit(t, anchors)
        if len(hits) > 1:
            add("L-ANCHOR", "error", f"{where}: line matches several exits {hits}")
        if hits and sl.section in ("P06", "P07", "P08"):
            add("L-ANCHOR", "error", f"{where}: non-exit line contains exit core {hits}")
        # L-HI gender
        if sl.tag.startswith("HI"):
            g = {"HI-F": "female", "HI-M": "male", "HI": "neutral"}[sl.tag]
            for v in gender_violations(t, g):
                add("L-HI-" + {"female": "F", "male": "M", "neutral": "N"}[g], "error", f"{where}: {v}")

    # L-ANCHOR (global): each core listed once in P12 and present in an exit line; cores not nested
    cores = [(x, lang, c) for x, d in anchors.items() for lang, c in d.items()]
    exit_text = [classify_exit(PLACEHOLDER_RX.sub("X", sl.text), anchors) for sl in lines if sl.kind == "exit"]
    flat = {x for hs in exit_text for x in hs}
    for x, lang, c in cores:
        label = f"{lang} core: {c}"
        if label.lower() not in body.lower().replace("’", "'"):
            add("L-ANCHOR", "error", f"{x} {lang}: core line missing in prompt")
        for y, lang2, c2 in cores:
            if (x, lang) != (y, lang2) and c.lower() in c2.lower():
                add("L-ANCHOR", "error", f"{x} {lang} core is inside {y} {lang2} core")
        if x not in flat:
            add("L-ANCHOR", "error", f"{x}: no exit line uses its core")

    # L-LEAK
    if leak_dirs:
        add_leak(body, leak_dirs, add)

    # L-SIZE
    try:
        import tiktoken
        n = len(tiktoken.get_encoding("o200k_base").encode(render(src, "bolna")))
        if n > 14000:
            add("L-SIZE", "error", f"{n} tokens > 14000")
        elif n > 10000:
            add("L-SIZE", "warn", f"{n} tokens > 10000")
        else:
            add("L-SIZE", "info", f"{n} tokens")
    except ImportError:
        add("L-SIZE", "warn", "tiktoken not installed")
    except RenderError:
        pass  # already reported as L-BRACE
    return issues


def _ngrams(text: str, n: int = 8) -> set[tuple]:
    toks = re.findall(r"[\wऀ-ॿ']+", text.lower())
    return {tuple(toks[i:i + n]) for i in range(len(toks) - n + 1)}


def add_leak(body: str, dirs: list[Path], add) -> None:
    mine = _ngrams(body)
    for d in dirs:
        if not d.exists():
            continue
        files = [d] if d.is_file() else [p for p in d.rglob("*") if p.suffix in (".txt", ".md")]
        for f in files:
            if f.name in ("ANALYSIS.md", "APPLICABLE.md"):
                continue
            try:
                theirs = _ngrams(f.read_text(encoding="utf-8", errors="ignore"))
            except OSError:
                continue
            shared = mine & theirs
            if shared:
                ex = " ".join(next(iter(shared)))
                add("L-LEAK", "error", f"{len(shared)} shared 8-grams with {f.relative_to(ROOT)}: '{ex}'")


LEAK_DIRS = [ROOT / "repos/CredVoice/prompts", ROOT / "repos/genie/src/prompts", ROOT / "refs/system_prompts_leaks"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--no-leak", action="store_true")
    a = ap.parse_args(argv)
    issues = lint(load_prompt(), None if a.no_leak else LEAK_DIRS)
    if a.json:
        print(json.dumps(issues, ensure_ascii=False, indent=1))
    else:
        for i in issues:
            print(f"{i['sev']:5} {i['rule']:11} {i['msg']}")
        errs = sum(i["sev"] == "error" for i in issues)
        warns = sum(i["sev"] == "warn" for i in issues)
        print(f"-- {errs} error(s), {warns} warning(s)")
    return 1 if any(i["sev"] == "error" for i in issues) else 0


if __name__ == "__main__":
    sys.exit(main())
