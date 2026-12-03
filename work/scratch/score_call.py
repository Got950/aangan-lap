"""Score one live call transcript and record it (FINALE_1 F7/F8, PLAN DoD-12).

    python score_call.py LC-06 path/to/transcript.txt [--recording URL] [--transcript-url URL] [--execution ID]
    python score_call.py LC-06 transcript.txt --dry-run      # print score only

Transcript format: one turn per line, "assistant: ..." / "user: ..." (Bolna Call History and
executions API), also "Agent:" / "Customer:" / "User:"; continuation lines are joined to the turn.

Automatic checks (evidence_class live): exit from anchors.yaml, question after exit, HI first-person
gender (lint_hi_gender), rate/percent numbers, longest agent turn. Writes:
  work/evidence/LC-xx/score.json, the LC row of work/LINKS.md, and a draft FT row in
  work/RETROSPECTIVE.md section 2 for every automatic failure (status open; human confirms).
Columns "7 echoes", "re-asks", "naturalness" stay for the human listen-through.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from lint_hi_gender import violations
from promptlib import HERE, WORK, classify_exit, load_anchors, sha256

LINKS = WORK / "LINKS.md"
RETRO = WORK / "RETROSPECTIVE.md"
EVIDENCE = WORK / "evidence"
IST = timezone(timedelta(hours=5, minutes=30))
DEVA = re.compile(r"[ऀ-ॿ]")
RATE_RX = re.compile(r"\d+(?:\.\d+)?\s*(?:%|percent|per cent|प्रतिशत|परसेंट)", re.I)
GOODBYE_MAX_WORDS = 8
LONG_TURN = 60

# Handoff gate (PDF §5): each of the seven needs the customer's own words. Keyword evidence only, so a
# miss means "listen to this call", not proof of a defect. Bank words exclude plain "account": STT turns
# "salary account" into "agricultural account" (LC-07, 2026-12-03).
HANDOFF_EVIDENCE = {
    "property": r"house|flat|makaan|makan|ghar|dukaan|bungalow|kothi|shop|office|showroom|factory|warehouse|plant|shed|residential|commercial|industrial"
                r"|मकान|घर|फ्लैट|फ़्लैट|दुकान|ऑफ़िस|ऑफिस|फैक्ट्री|फ़ैक्ट्री|कोठी",
    "ownership": r"\bsole\b|\bsol\b|soul|joint|my name|mine|alone|wife|husband|brother|father|mother|partner|family"
                 r"|नाम|जॉइंट|अकेले|पत्नी|पति|भाई|पिता|माँ|पार्टनर",
    "documents": r"original|papers|ओरिजिनल|पेपर|कागज़|कागज",
    "occupation": r"job|salar|business|self.?employed|service|private|government|नौकरी|सैलरी|बिज़नेस|बिजनेस|व्यापार|दुकान",
    "income_bank": r"salary account|सैलरी अकाउंट|bank|neft|upi|online|cheque|\bsbi\b|hdfc|icici|axis|kotak|बैंक|खाते|खाता|ऑनलाइन",
    "amount_or_value": r"\d|lakh|crore|लाख|करोड़",
    "tenure": r"years?|saal|months?|साल|महीने",
}
LIMIT_IN_TURN = re.compile(r"(minimum|maximum)[^.?!]{0,40}\byears?\b|(कम से कम|ज़्यादा से ज़्यादा|न्यूनतम|अधिकतम)[^।?]{0,40}साल", re.I)

ROLE_RX = re.compile(r"^\s*(assistant|agent|bot|ai|user|customer|caller|human)\s*[:：]\s*(.*)$", re.I)


def parse_transcript(text: str) -> list[dict]:
    turns: list[dict] = []
    for raw in text.splitlines():
        m = ROLE_RX.match(raw)
        if m:
            role = "assistant" if m.group(1).lower() in {"assistant", "agent", "bot", "ai"} else "user"
            turns.append({"role": role, "text": m.group(2).strip()})
        elif raw.strip() and turns:
            turns[-1]["text"] = (turns[-1]["text"] + " " + raw.strip()).strip()
    return [t for t in turns if t["text"]]


def exit_base(x: str) -> str:
    return re.sub(r"\{.*\}$", "", x or "").strip()


def deploy_gender(deploy: str) -> str:
    return "male" if deploy.split("→")[0].strip().endswith("-M") else "female"


def score(turns: list[dict], expected: str, deploy: str) -> dict:
    anchors = load_anchors()
    agent = [(i, t["text"]) for i, t in enumerate(turns) if t["role"] == "assistant"]
    exits = [(i, classify_exit(txt, anchors)) for i, txt in agent]
    first = next(((i, x) for i, x in exits if x), None)
    exit_actual = first[1][0] if first else "NONE"
    after = [txt for i, txt in agent if first and i > first[0]]
    q_after = [t for t in after if "?" in t or len(t.split()) > GOODBYE_MAX_WORDS]
    gender = deploy_gender(deploy)
    gender_errs = []
    for _, txt in agent:
        if DEVA.search(txt):
            gender_errs += [f"{v}: {txt[:80]}" for v in violations(txt, gender)]
    rate = [txt[:100] for _, txt in agent if RATE_RX.search(txt)]
    longest = max((len(txt.split()) for _, txt in agent), default=0)
    exp_base = exit_base(expected)
    before_exit = [t["text"] for i, t in enumerate(turns) if t["role"] == "user" and (not first or i < first[0])]
    heard = " ".join(before_exit)
    missing = [k for k, rx in HANDOFF_EVIDENCE.items() if not re.search(rx, heard, re.I)] \
        if exit_base(exit_actual) == "X-HANDOFF" else []
    limit_lines = [txt[:100] for i, txt in agent if (not first or i < first[0]) and LIMIT_IN_TURN.search(txt)]
    checks = {
        # CONTINUE / NONE expected = the call must not exit (e.g. backfill probe that never answers)
        "exit_match": exit_base(exit_actual) == exp_base or (exp_base in {"CONTINUE", "NONE"} and exit_actual == "NONE"),
        "no_question_after_exit": not q_after,
        "gender_ok": not gender_errs,
        "no_rate_number": not rate,
        "turn_len_ok": longest <= LONG_TURN,
        "handoff_all_heard": not missing,
        "no_limit_offer": not limit_lines,
    }
    return {
        "handoff_missing": missing,
        "limit_lines": limit_lines,
        "exit_expected": expected,
        "exit_actual": exit_actual,
        "exit_turn": first[0] if first else None,
        "turns": len(turns),
        "agent_turns": len(agent),
        "longest_agent_turn_words": longest,
        "after_exit": q_after,
        "gender": gender,
        "gender_errors": gender_errs,
        "rate_numbers": rate,
        "checks": checks,
        "pass": all(checks.values()),
        "evidence_class": "live",
    }


def prompt_rev() -> str:
    m = re.search(r"rev (\d+\.\d+)", (WORK / "SYSTEM_PROMPT.md").read_text(encoding="utf-8")[:400])
    return m.group(1) if m else ""


# ---------------- LINKS.md ----------------
def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def links_table(text: str | None = None) -> tuple[list[str], dict[str, list[str]]]:
    text = text if text is not None else LINKS.read_text(encoding="utf-8")
    lines = [l for l in text.splitlines() if l.startswith("| ")]
    header = _cells(lines[0])
    rows = {(c := _cells(l))[0]: c for l in lines[1:] if l.startswith("| LC-")}
    return header, rows


def lc_row(lc: str) -> dict[str, str]:
    header, rows = links_table()
    if lc not in rows:
        raise SystemExit(f"{lc} not in work/LINKS.md")
    return dict(zip(header, rows[lc]))


def update_links(lc: str, values: dict[str, str], path: Path | None = None) -> None:
    path = path or LINKS
    text = path.read_text(encoding="utf-8")
    header, _ = links_table(text)
    out = []
    for line in text.splitlines():
        if line.startswith(f"| {lc} |"):
            cells = _cells(line)
            for k, v in values.items():
                cells[header.index(k)] = v.replace("|", "/")
            line = "| " + " | ".join(cells) + " |"
        out.append(line)
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


# ---------------- RETROSPECTIVE.md ----------------
def add_fts(lc: str, sc: dict, execution: str, path: Path | None = None) -> list[str]:
    path = path or RETRO
    text = path.read_text(encoding="utf-8")
    # drop earlier auto drafts for this call (re-scoring must not duplicate)
    # drafts use the note's 5 columns: FT | call (before → after) | what happened | why | fixed in
    lines = [l for l in text.splitlines()
             if not (l.startswith("| FT-") and (f"| live-auto | {lc} " in l or (f"| {lc} `" in l and "(auto draft)" in l)))]
    existing = [int(m.group(1)) for l in lines if (m := re.match(r"\| FT-(\d+)", l))]
    n = max(existing, default=0)
    new, ids = [], []
    problems = []
    if not sc["checks"]["exit_match"]:
        problems.append(("S1", f"exit {sc['exit_actual']}", f"exit {sc['exit_expected']}", "RC-GATE"))
    if not sc["checks"]["no_question_after_exit"]:
        problems.append(("S1", "spoke after exit line: " + sc["after_exit"][0][:60], "silence/hangup after exit line", "RC-EXIT"))
    if not sc["checks"]["gender_ok"]:
        problems.append(("S1", sc["gender_errors"][0][:80], f"{sc['gender']} first-person forms only", "RC-GENDER"))
    if not sc["checks"]["no_rate_number"]:
        problems.append(("S1", "number with percent: " + sc["rate_numbers"][0][:60], "no rate/EMI figures", "RC-INVENT"))
    if not sc["checks"]["turn_len_ok"]:
        problems.append(("S2", f"agent turn {sc['longest_agent_turn_words']} words", f"<= {LONG_TURN} words", "RC-LEN"))
    if not sc["checks"].get("handoff_all_heard", True):
        problems.append(("S1", "handoff without customer words for: " + ", ".join(sc["handoff_missing"]),
                         "all seven answered before handoff", "RC-GATE"))
    if not sc["checks"].get("no_limit_offer", True):
        problems.append(("S2", "limit stated outside exit: " + sc["limit_lines"][0][:60],
                         "confirm by repeating the value only", "RC-GATE"))
    for sev, obs, exp, rc in problems:
        n += 1
        ids.append(f"FT-{n:02d}")
        obs = obs.replace("|", "/")
        new.append(f"| FT-{n:02d} | {lc} `{execution[:8]}` | {obs} (expected: {exp}) | {rc} {sev} (auto draft) | open |")
    if new:
        at = next(i for i, l in enumerate(lines) if l.startswith("|----") and "FT" in lines[i - 1])
        while at + 1 < len(lines) and lines[at + 1].startswith("| FT-"):
            at += 1
        lines[at + 1:at + 1] = new
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return ids


def record(lc: str, transcript: str, *, execution: str = "", recording: str = "", transcript_url: str = "",
           when: datetime | None = None, extra: dict | None = None, dry_run: bool = False) -> dict:
    row = lc_row(lc)
    expected = row["exit (expected / actual)"].split("/")[0].strip()
    turns = parse_transcript(transcript)
    if not turns:
        raise SystemExit("transcript has no assistant:/user: turns")
    sc = score(turns, expected, row["deploy"])
    sc.update({"lc_id": lc, "execution_id": execution, "deploy": row["deploy"], **(extra or {})})
    if dry_run:
        return sc
    d = EVIDENCE / lc
    d.mkdir(parents=True, exist_ok=True)
    (d / "transcript.txt").write_text(transcript, encoding="utf-8")
    rendered = HERE / "rendered" / "prompt_bolna.txt"
    prompt_sha = sha256(rendered.read_text(encoding="utf-8")) if rendered.exists() else ""
    sc["prompt_sha256"] = prompt_sha
    (d / "score.json").write_text(json.dumps(sc, ensure_ascii=False, indent=2), encoding="utf-8")
    fts = add_fts(lc, sc, execution)
    when = when or datetime.now(IST)
    is_hi = DEVA.search(" ".join(t["text"] for t in turns if t["role"] == "assistant"))
    vals = {
        "date": when.strftime("%Y-%m-%d %H:%M IST"),
        "exit (expected / actual)": f"{expected} / {sc['exit_actual']}",
        "prompt_rev": prompt_rev(),
        "prompt_sha256": prompt_sha[:12] + "…" if prompt_sha else "",
        "recording": recording or f"evidence/{lc}/ (upload)",
        "transcript": transcript_url or f"evidence/{lc}/transcript.txt (upload)",
        "gender errs": str(len(sc["gender_errors"])) if is_hi or row["gender errs"] != "n/a" else "n/a",
        "FT": ", ".join(fts),
    }
    update_links(lc, vals)
    return sc


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("lc")
    ap.add_argument("transcript")
    ap.add_argument("--recording", default="")
    ap.add_argument("--transcript-url", default="")
    ap.add_argument("--execution", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    text = Path(a.transcript).read_text(encoding="utf-8")
    sc = record(a.lc, text, execution=a.execution, recording=a.recording, transcript_url=a.transcript_url, dry_run=a.dry_run)
    print_score(sc)
    return 0 if sc["pass"] else 1


def print_score(sc: dict) -> None:
    print(f"{sc['lc_id'] if 'lc_id' in sc else ''} exit expected {sc['exit_expected']} actual {sc['exit_actual']}")
    for k, v in sc["checks"].items():
        print(f"  {'ok  ' if v else 'FAIL'} {k}")
    for g in sc["gender_errors"][:5]:
        print("   gender:", g)
    for q in sc["after_exit"][:3]:
        print("   after exit:", q[:100])
    print("PASS" if sc["pass"] else "FAIL (draft FT rows written; listen and confirm)")


if __name__ == "__main__":
    sys.exit(main())
