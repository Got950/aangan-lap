"""Shared helpers: prompt loading, spoken-line extraction, anchors, exit classification."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
ROOT = WORK.parent
PROMPT_PATH = WORK / "SYSTEM_PROMPT.md"
ANCHORS_PATH = HERE / "anchors.yaml"

VARS = [
    "company_name", "customer_name", "agent_name", "agent_gender",
    "current_date", "current_day", "current_time",
    "additional_context_from_rag", "language_to_speak",
    "conversation_history", "customer_utterance",
]
# keys passed per call as recipient_data / dynamic variables (history + utterance come from the message log)
CALL_VARS = VARS[:9]

PLACEHOLDER_RX = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
COMMENT_RX = re.compile(r"<!--.*?-->\s*", re.S)

# spoken-line labels: "Agent (EN):", "Agent (HI-F):", "Ask (HI):", "EN:", "HI:"
SPOKEN_RX = re.compile(r"^\s*(?:(?:Agent|Ask)\s*\((EN|HI|HI-F|HI-M)\)|(EN|HI))\s*:\s*(.+)$")


@dataclass
class SpokenLine:
    lineno: int
    tag: str        # EN | HI | HI-F | HI-M
    kind: str       # agent | ask | exit
    text: str
    section: str = ""   # P-id of enclosing section, e.g. P12


SECTION_RX = re.compile(r"^##\s+(P\d\d)\b")


def load_prompt(path: Path = PROMPT_PATH) -> str:
    return path.read_text(encoding="utf-8")


def strip_comments(src: str) -> str:
    return COMMENT_RX.sub("", src)


def spoken_lines(src: str) -> list[SpokenLine]:
    out = []
    section = ""
    for i, line in enumerate(src.splitlines(), 1):
        sm = SECTION_RX.match(line)
        if sm:
            section = sm.group(1)
            continue
        m = SPOKEN_RX.match(line)
        if not m:
            continue
        tag = m.group(1) or m.group(2)
        if line.lstrip().startswith("Agent"):
            kind = "agent"
        elif line.lstrip().startswith("Ask"):
            kind = "ask"
        else:
            kind = "exit"
        out.append(SpokenLine(i, tag, kind, m.group(3).strip(), section))
    return out


def load_anchors(path: Path = ANCHORS_PATH) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _norm(s: str) -> str:
    s = s.lower().replace("’", "'")
    s = re.sub(r"\s+", " ", s)
    return s


def classify_exit(text: str, anchors: dict | None = None) -> list[str]:
    """Return exit ids whose anchor core appears in text (case-insensitive)."""
    anchors = anchors or load_anchors()
    t = _norm(text)
    return [xid for xid, langs in anchors.items() if any(_norm(v) in t for v in langs.values())]


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class DictWithMissing(dict):
    """Own copy of the Bolna format_map behaviour (PLAN B-01): missing key -> ''."""

    def __missing__(self, key):
        return ""
