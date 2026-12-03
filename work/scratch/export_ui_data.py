"""WS-U2: emit ui/public/data/*.json from repo artifacts (PLAN §6.13 data contracts).

    python export_ui_data.py            # writes ../../ui/public/data/

Rules (D-14, R-26): UI renders these files only; no gate logic / prompt rendering in TS.
PII: digit runs >= 7 masked; no secrets read.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

from lint_prompt import LEAK_DIRS, lint
from oracle import evaluate
from promptlib import (HERE, ROOT, VARS, WORK, DictWithMissing, load_anchors, load_prompt,
                       sha256, strip_comments)
from render_prompt import render
from test_oracle import to_turns

OUT = ROOT / "ui" / "public" / "data"
PII_RX = re.compile(r"\d{7,}")
SEVERITIES = {"S1", "S2", "S3"}


def mask(obj):
    if isinstance(obj, str):
        return PII_RX.sub(lambda m: "•" * len(m.group(0)), obj)
    if isinstance(obj, list):
        return [mask(x) for x in obj]
    if isinstance(obj, dict):
        return {k: (v if "sha256" in k else mask(v)) for k, v in obj.items()}
    return obj


def md_tables(text: str) -> list[list[dict]]:
    """Parse GitHub-style pipe tables -> list of tables (list of row dicts)."""
    tables, cur, header = [], None, None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", s[1:-1])]
            if header is None:
                header, cur = cells, []
            elif all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            else:
                cur.append(dict(zip(header, cells)))
        else:
            if header is not None:
                tables.append(cur)
            header, cur = None, None
    if header is not None:
        tables.append(cur)
    return tables


def prompt_json(src: str) -> dict:
    body = strip_comments(src)
    rev = re.search(r"rev (\d+\.\d+)", src)
    ms = list(re.finditer(r"^## (P\d\d) · (.+)$", body, re.M))
    sections = [{"id": m.group(1), "title": m.group(2).strip(),
                 "text": body[m.end():(ms[i + 1].start() if i + 1 < len(ms) else len(body))].strip()}
                for i, m in enumerate(ms)]
    issues = lint(src, LEAK_DIRS)
    tokens = next((int(re.search(r"\d+", i["msg"]).group()) for i in issues if i["rule"] == "L-SIZE"), None)
    bolna = render(src, "bolna")
    return {
        "rev": rev.group(1) if rev else "0",
        "tokens": tokens,
        "sha256_bolna": sha256(bolna),
        "sha256_retell": sha256(render(src, "retell")),
        "sections": sections,
        "lint": [{"rule": i["rule"], "sev": i["sev"], "msg": i["msg"]} for i in issues],
    }


def plan_rows() -> dict:
    plan = (ROOT / "PLAN.md").read_text(encoding="utf-8")
    rows = {}
    for t in md_tables(plan):
        for r in t:
            rid = r.get("ID", "")
            if re.fullmatch(r"T-\d+[a-z]?", rid) and "behavior" in " ".join(r.keys()):
                rows[rid] = r
    return rows


GATE_CRITICAL = re.compile(r"^T-(2[1-9]|3[0-8]|41|4[4-8]|63|64|68|01|02)[a-z]?$")


def matrix_json() -> list[dict]:
    scen = yaml.safe_load((HERE / "scenarios.yaml").read_text(encoding="utf-8"))
    rows = plan_rows()
    out = []
    for rid in sorted(set(rows) | set(scen), key=lambda x: (int(re.search(r"\d+", x).group()), x)):
        r = rows.get(rid, {})
        s = scen.get(rid)
        o = evaluate(to_turns(s["turns"])) if s else None
        out.append({
            "id": rid,
            "cat": r.get("cat", ""),
            "lang": r.get("L", ""),
            "behavior": r.get("customer behavior (STT form)", r.get("customer behavior", "")),
            "path": r.get("expected path", ""),
            "exit": r.get("exit", s["expect"] if s else ""),
            "assertion": r.get("assertion", ""),
            "gate_critical": bool(GATE_CRITICAL.match(rid)),
            "oracle": None if not s else {
                "expected": s["expect"], "actual": o.exit, "reason": o.reason,
                "answered": o.answered, "pass": o.exit == s["expect"] and (o.reason == s.get("reason", o.reason)),
            },
        })
    return out


def calls_json(prompt_meta: dict) -> list[dict]:
    text = (WORK / "LINKS.md").read_text(encoding="utf-8")
    calls = []
    for t in md_tables(text):
        for r in t:
            if not re.fullmatch(r"LC-\d+", r.get("LC", "")):
                continue
            exp, _, act = r.get("exit (expected / actual)", "").partition("/")
            rec = r.get("recording", "")
            calls.append({
                "lc_id": r["LC"], "date": r.get("date", ""), "deploy": r.get("deploy", ""),
                "lang": r.get("lang", ""), "scenario": r.get("scenario", ""),
                "exit_expected": exp.strip(), "exit_actual": act.strip(),
                "prompt_rev": r.get("prompt_rev", ""), "prompt_sha256": r.get("prompt_sha256", ""),
                "recording_url": rec if rec.startswith("http") else "",
                "transcript_url": r.get("transcript", "") if r.get("transcript", "").startswith("http") else "",
                "checks": {k: r.get(k, "") for k in ("7 echoes", "re-asks", "gender errs", "naturalness")},
                "ft_ids": [x for x in re.split(r"[,\s]+", r.get("FT", "")) if x],
                # recorded = call placed and scored (score_call.py); public link may still be pending upload
                "status": "recorded" if rec.startswith("http") or act.strip() else "planned",
                "evidence_class": "live",
            })
    return calls


FT_ALIASES = {"what happened": "observed", "why": "RC", "fixed in": "patch (AP)"}


def ft_json() -> list[dict]:
    text = (WORK / "RETROSPECTIVE.md").read_text(encoding="utf-8")
    out = []
    for t in md_tables(text):
        for r in t:
            if re.fullmatch(r"FT-\d+", r.get("FT", "")):
                # note columns (plain English) -> dashboard keys; rows with a call id are live evidence
                row = {FT_ALIASES.get(k, k): v for k, v in r.items()}
                fixed = row.get("patch (AP)", "").strip().lower()
                row.setdefault("status", "open" if not fixed or fixed.startswith(("open", "not fixed")) else "closed")
                if "sev" not in row and (m := re.search(r"\bS[123]\b", row.get("RC", ""))):
                    row["sev"] = m.group(0)
                src = r.get("source", "live" if any(k.startswith("call") for k in r) else "")
                out.append({**row, "evidence_class": "live" if src.startswith("live") else "simulation"})
    return out


def md_sections(path: Path) -> dict:
    return {"path": str(path.relative_to(ROOT)).replace("\\", "/"), "markdown": path.read_text(encoding="utf-8")}


def variables_json() -> dict:
    text = (WORK / "VARIABLES.md").read_text(encoding="utf-8")
    tables = md_tables(text)
    presets = {}
    src = load_prompt()
    bolna = render(src, "bolna")
    for b in sorted((HERE / "bindings").glob("*.json")):
        data = json.loads(b.read_text(encoding="utf-8"))
        presets[b.stem] = {"values": data, "rendered": bolna.format_map(DictWithMissing(data))}
    return {"vars": VARS, "binding": tables[0] if tables else [], "normalizer": tables[1] if len(tables) > 1 else [],
            "presets": presets, "targets": {"bolna": bolna, "retell": render(src, "retell")}}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    src = load_prompt()
    pj = prompt_json(src)
    generated = datetime.now(timezone.utc).isoformat(timespec="seconds")
    files = {
        "meta.json": {"generated": generated, "prompt_rev": pj["rev"], "sim_available": False,
                      "sim_note": "B-2: no LLM API key on build host; sim_runner deferred. Gate logic covered by oracle."},
        "prompt.json": pj,
        "anchors.json": load_anchors(),
        "matrix.json": matrix_json(),
        "calls.json": calls_json(pj),
        "ft.json": ft_json(),
        "sim_report.json": {"run_id": None, "model": None, "params": {}, "seeds": [], "noise_modes": [],
                            "rows": [], "evidence_class": "simulation"},
        "variables.json": variables_json(),
        "docs.json": {"retro": md_sections(WORK / "RETROSPECTIVE.md"), "plan": md_sections(ROOT / "PLAN.md"),
                      "status": md_sections(ROOT / "STATUS.md")},
    }
    for name, obj in files.items():
        (OUT / name).write_text(json.dumps(mask(obj), ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{name}: {(OUT / name).stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
