"""L-HI-F / L-HI-M: first-person gender agreement lint for Hindi agent lines.

Usage:
    python lint_hi_gender.py --gender female "मैं बता सकती हूँ"
    python lint_hi_gender.py --file transcript.txt --gender male   # one agent line per row

API:
    violations(text, gender) -> list[str]   gender in {female, male, neutral}
"""
from __future__ import annotations

import argparse
import re
import sys

# words ending in -ा / -ी that are not gendered verb forms when followed by हूँ
_KEEP = {"भी", "ही", "जी", "यहाँ", "वहाँ", "अभी", "सही", "AI"}

HUN = r"(?:हूँ|हूं)"

# masculine first-person signals
MASC = [
    (r"(\S+ा)\s+" + HUN, "masc participle + हूँ"),
    (r"\S+(?:ूँगा|ूंगा)\b", "masc future -ऊँगा"),
    (r"मैं[^।?!.,]*?\b(?:गया|सकता|चाहता|करता|बोलता)\b", "masc form in a मैं clause"),
    (r"मैं[^।?!.,]*?\bरहा था\b", "masc past progressive"),
    (r"(?:^|[\s,।])समझ गया\b", "समझ गया"),
]
# feminine first-person signals
FEM = [
    (r"(\S+ी)\s+" + HUN, "fem participle + हूँ"),
    (r"\S+(?:ूँगी|ूंगी)\b", "fem future -ऊँगी"),
    (r"मैं[^।?!.,]*?\b(?:गई|गयी|सकती|चाहती|करती|बोलती)\b", "fem form in a मैं clause"),
    (r"मैं[^।?!.,]*?\bरही थी\b", "fem past progressive"),
    (r"(?:^|[\s,।])समझ गई\b", "समझ गई"),
]

# Python's \b is unreliable around Devanagari combining marks; emulate with lookarounds.
_DEV_WORD = "[ऀ-ॣ०-ॿ\\w]"  # Devanagari letters/marks/digits; excludes danda U+0964/5


def _fix_boundaries(pattern: str) -> str:
    return pattern.replace(r"\b", rf"(?:(?<!{_DEV_WORD})|(?!{_DEV_WORD}))")


MASC = [(re.compile(_fix_boundaries(p)), m) for p, m in MASC]
FEM = [(re.compile(_fix_boundaries(p)), m) for p, m in FEM]


def _hits(text: str, rules) -> list[str]:
    out = []
    for rx, msg in rules:
        for m in rx.finditer(text):
            if m.groups() and m.group(1) in _KEEP:
                continue
            out.append(f"{msg}: '{m.group(0).strip()}'")
    return out


def violations(text: str, gender: str) -> list[str]:
    gender = gender.lower()
    if gender == "female":
        return _hits(text, MASC)
    if gender == "male":
        return _hits(text, FEM)
    if gender == "neutral":
        return _hits(text, MASC) + _hits(text, FEM)
    raise ValueError(f"unknown gender {gender!r}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gender", required=True, choices=["female", "male", "neutral"])
    ap.add_argument("--file")
    ap.add_argument("text", nargs="?")
    a = ap.parse_args(argv)
    lines = open(a.file, encoding="utf-8").read().splitlines() if a.file else [a.text or ""]
    bad = 0
    for i, line in enumerate(lines, 1):
        for v in violations(line, a.gender):
            bad += 1
            print(f"{i}: {v}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
