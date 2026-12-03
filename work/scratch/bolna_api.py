"""Bolna driver for FINALE_1 (agents as code + evidence pull). Stdlib only.

    python bolna_api.py render                 # no key: rendered/agent_<AGT>.json + rendered/deployed_<AGT>.txt
    python bolna_api.py deploy [AGT ...]       # create/update agents via API, then G-cfg check on what Bolna stored
    python bolna_api.py status                 # key, agent ids, deployed date vs today (IST)
    python bolna_api.py pull LC-01 [--execution ID] [--hours 6] [--wait]
                                               # newest finished call of that LC's agent -> evidence/, score, LINKS, FT
    python bolna_api.py call LC-01 --to +91XXXXXXXXXX [--wait]
                                               # optional phone mode ("Get a call from agent" via API)

Key: env BOLNA_API_KEY, or a line BOLNA_API_KEY=bn-... in <repo>/.bolna.env (git-ignored by *.env).
API facts (docs read 2026-12-02): POST/PUT /v2/agent[/{id}], GET /v2/agent/{id},
GET /v2/agent/{id}/executions?from&to (UTC, <=7 days), GET /executions/{id}, POST /call.

Variables: Bolna fills {var} with format_map (missing -> ""). Web Call from the dashboard sends no
per-call data, so each agent's prompt is deployed with its binding pre-filled (bindings/*.json) and
current_date/current_day set to today's IST date. {current_time} stays a placeholder: Bolna fills it as
a system variable (and appends date/time to the prompt anyway). Re-run `deploy` on each calling day;
`pull` warns when the call date differs from the deployed date. The submitted prompt stays the
template (work/SYSTEM_PROMPT.md -> rendered/prompt_bolna.txt); deployed_<AGT>.txt is template + binding.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import deploy_check
import score_call
from promptlib import HERE, ROOT, sha256

API = "https://api.bolna.ai"
IST = timezone(timedelta(hours=5, minutes=30))
RENDERED = HERE / "rendered"
IDS = HERE / "bolna_agents.json"
PLATFORM = HERE.parent / "platform"
EXPECTED = json.loads((HERE / "agent_config_expected.json").read_text(encoding="utf-8"))

MODEL = "gpt-4.1"
MAX_TOKENS = 300
KEYWORDS = "lakh, crore, residential, commercial, industrial, agricultural, salaried, original, EMI, Aangan"
DEPLOYS = {
    "AGT-EN-F": {"binding": "EN-F.json", "lang": "en", "welcome": "EN", "voice": ("Priya", "priya")},
    "AGT-HI-F": {"binding": "HI-F.json", "lang": "hi", "welcome": "HI", "voice": ("Priya", "priya")},
    "AGT-HI-M": {"binding": "HI-M.json", "lang": "hi", "welcome": "HI", "voice": ("Shubh", "shubh")},
}
PREFILL = ["company_name", "customer_name", "agent_name", "agent_gender", "current_date", "current_day",
           "additional_context_from_rag", "language_to_speak"]
DONE = {"completed", "call-disconnected", "balance-low", "busy", "no-answer", "canceled", "failed", "stopped", "error"}


# ---------------- config as code ----------------
def today_ist() -> datetime:
    return datetime.now(IST)


def binding(dep: str, now: datetime) -> dict:
    b = json.loads((HERE / "bindings" / DEPLOYS[dep]["binding"]).read_text(encoding="utf-8"))
    b["current_date"] = now.strftime("%Y-%m-%d")
    b["current_day"] = now.strftime("%A")
    return b


def fill(template: str, values: dict) -> str:
    out = template
    for k in PREFILL:
        out = out.replace("{" + k + "}", str(values.get(k, "")))
    return out


def agent_body(dep: str, now: datetime | None = None) -> tuple[dict, str]:
    now = now or today_ist()
    spec = DEPLOYS[dep]
    b = binding(dep, now)
    prompt = fill((RENDERED / "prompt_bolna.txt").read_text(encoding="utf-8"), b)
    welcome = fill(EXPECTED["welcome"][spec["welcome"]], b)
    online = EXPECTED["check_user_online_message"][spec["welcome"]]
    cancel = (PLATFORM / "call_cancellation_prompt.txt").read_text(encoding="utf-8").strip()
    voice, voice_id = spec["voice"]
    body = {
        "agent_config": {
            "agent_name": dep,
            "agent_welcome_message": welcome,
            "agent_type": "other",
            "tasks": [{
                "task_type": "conversation",
                "toolchain": {"execution": "sequential", "pipelines": [["transcriber", "llm", "synthesizer"]]},
                "tools_config": {
                    "llm_agent": {
                        "agent_type": "simple_llm_agent",
                        "agent_flow_type": "streaming",
                        "llm_config": {"provider": "openai", "family": "openai", "model": MODEL,
                                       "max_tokens": MAX_TOKENS, "temperature": 0.2},
                    },
                    "synthesizer": {
                        "provider": "sarvam",
                        "provider_config": {"voice": voice, "voice_id": voice_id, "model": "bulbul:v3",
                                            "language": spec["lang"], "speed": 1.0},
                        "stream": True, "buffer_size": 150, "audio_format": "wav",
                    },
                    "transcriber": {"provider": "sarvam", "model": "saaras:v4", "language": spec["lang"],
                                    "stream": True, "encoding": "linear16", "sampling_rate": 16000,
                                    "endpointing": 600, "keywords": KEYWORDS},
                    "input": {"provider": "plivo", "format": "wav"},
                    "output": {"provider": "plivo", "format": "wav"},
                },
                "task_config": {
                    "hangup_after_silence": 25,
                    "call_terminate": 600,
                    "hangup_after_LLMCall": True,
                    "call_cancellation_prompt": cancel,
                    "number_of_words_for_interruption": 2,
                    "backchanneling": False,
                    "use_fillers": False,
                    "ambient_noise": False,
                    "voicemail": False,
                    "check_if_user_online": True,
                    "check_user_online_message": online,
                    "trigger_user_online_message_after": 10,
                    "welcome_message_delay": 0,
                    "discard_pre_welcome_utterance": True,
                },
            }],
        },
        "agent_prompts": {"task_1": {"system_prompt": prompt}},
    }
    return body, prompt


def render_all(now: datetime | None = None) -> dict:
    RENDERED.mkdir(exist_ok=True)
    out = {}
    for dep in DEPLOYS:
        body, prompt = agent_body(dep, now)
        (RENDERED / f"agent_{dep}.json").write_text(json.dumps(body, ensure_ascii=False, indent=2), encoding="utf-8")
        (RENDERED / f"deployed_{dep}.txt").write_text(prompt, encoding="utf-8")
        out[dep] = sha256(prompt)
    return out


def preflight() -> str:
    r = subprocess.run([sys.executable, "preflight.py"], cwd=HERE, capture_output=True, text=True,
                       encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if "preflight PASS" not in r.stdout:
        sys.stdout.write(r.stdout + r.stderr)
        raise SystemExit("preflight did not PASS: fix work/SYSTEM_PROMPT.md first (FINALE_1 §6)")
    return sha256((RENDERED / "prompt_bolna.txt").read_text(encoding="utf-8"))


# ---------------- HTTP ----------------
def api_key() -> str:
    names = ("BOLNA_API_KEY", "BOLONA_API_KEY")  # .env in the repo uses the second spelling
    key = next((os.environ[n].strip() for n in names if os.environ.get(n)), "")
    env = ROOT / ".bolna.env"
    for f in (ROOT / ".bolna.env", ROOT / ".env"):
        if key or not f.exists():
            continue
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            k, _, v = line.partition("=")
            if k.strip() in names and v.strip():
                key = v.strip().strip('"').strip("'")
                break
    if not key:
        raise SystemExit("no key: Bolna dashboard -> Developers -> API Keys -> create; put BOLNA_API_KEY=... in " + str(env))
    return key


def api(method: str, path: str, body: dict | None = None, query: dict | None = None):
    url = API + path + ("?" + urllib.parse.urlencode(query) if query else "")
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {api_key()}", "Content-Type": "application/json", "User-Agent": "assign-cli/1"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        raise SystemExit(f"{method} {path} -> HTTP {e.code}: {e.read()[:3000].decode('utf-8', 'replace')}")
    return json.loads(raw) if raw else {}


def load_ids() -> dict:
    return json.loads(IDS.read_text(encoding="utf-8")) if IDS.exists() else {}


# ---------------- commands ----------------
def cmd_render(_a) -> int:
    sha = preflight()
    shas = render_all()
    print(f"template prompt_bolna.txt sha256 {sha}")
    for dep, s in shas.items():
        print(f"{dep}: rendered/agent_{dep}.json, rendered/deployed_{dep}.txt (sha256 {s[:12]}…)")
    return 0


def cmd_deploy(a) -> int:
    sha = preflight()
    now = today_ist()
    render_all(now)
    ids = load_ids()
    rc = 0
    bad = [x for x in a.agents if x not in DEPLOYS]
    if bad:
        raise SystemExit(f"unknown agent {bad}; choose from {list(DEPLOYS)}")
    for dep in a.agents or list(DEPLOYS):
        body, prompt = agent_body(dep, now)
        if dep in ids.get("agents", {}):
            api("PUT", f"/v2/agent/{ids['agents'][dep]}", body)
            print(f"{dep}: updated {ids['agents'][dep]}")
        else:
            r = api("POST", "/v2/agent", body)
            ids.setdefault("agents", {})[dep] = r["agent_id"]
            print(f"{dep}: created {r['agent_id']}")
        ids.setdefault("deployed", {})[dep] = {"date_ist": now.strftime("%Y-%m-%d"), "template_sha256": sha,
                                                "deployed_sha256": sha256(prompt)}
        IDS.write_text(json.dumps(ids, indent=2), encoding="utf-8")
        stored = api("GET", f"/v2/agent/{ids['agents'][dep]}")
        (RENDERED / f"stored_{dep}.json").write_text(json.dumps(stored, ensure_ascii=False, indent=2), encoding="utf-8")
        fails, warns = deploy_check.check(stored, dep)
        for w in warns:
            print("   WARN", w)
        for f in fails:
            print("   FAIL", f)
        rc |= bool(fails)
    print("deploy OK" if not rc else "deploy has FAILs (see above)")
    return rc


def cmd_status(_a) -> int:
    ids = load_ids()
    me = api("GET", "/user/me")
    print("key ok:", {k: me.get(k) for k in ("name", "email", "wallet", "balance") if k in me} or "yes")
    today = today_ist().strftime("%Y-%m-%d")
    for dep in DEPLOYS:
        aid = ids.get("agents", {}).get(dep)
        d = ids.get("deployed", {}).get(dep, {})
        flag = "" if d.get("date_ist") == today else "  <- re-run deploy (date)"
        print(f"{dep}: {aid or 'not created'} deployed {d.get('date_ist', '-')}{flag}")
    return 0


def _utc(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def used_executions() -> set:
    out = set()
    for f in score_call.EVIDENCE.glob("LC-*/execution.json"):
        out.add(json.loads(f.read_text(encoding="utf-8")).get("id"))
    return out


def find_execution(agent_id: str, hours: float, lc: str) -> dict:
    now = datetime.now(timezone.utc)
    q = {"from": _utc(now - timedelta(hours=hours)), "to": _utc(now + timedelta(minutes=5)), "page_size": 50}
    data = api("GET", f"/v2/agent/{agent_id}/executions", query=q).get("data", [])
    mine = {json.loads(p.read_text(encoding="utf-8")).get("id") for p in [score_call.EVIDENCE / lc / "execution.json"] if p.exists()}
    taken = used_executions() - mine
    cands = sorted((e for e in data if e.get("id") not in taken), key=lambda e: e.get("created_at", ""), reverse=True)
    if not cands:
        raise SystemExit(f"no unassigned call for this agent in the last {hours} h (place the Web Call first)")
    for e in cands[:5]:
        print(f"   candidate {e.get('id')} {e.get('created_at')} {e.get('status')} {e.get('conversation_duration')}s")
    done = [e for e in cands if e.get("status") == "completed" and (e.get("conversation_duration") or 0) > 0]
    if len(done) > 1:
        print(f"WARN {len(done)} unassigned completed calls on this agent: taking the newest. "
              "Pull right after each call, or pass --execution <id>.")
    return cands[0]


def wait_done(eid: str) -> dict:
    for _ in range(120):
        e = api("GET", f"/executions/{eid}")
        if e.get("status") in DONE and (e.get("transcript") or e.get("status") != "completed"):
            return e
        time.sleep(10)
    raise SystemExit(f"execution {eid} still not finished")


def download_recording(url: str, dest_dir: Path) -> tuple[Path | None, bool]:
    exts = {"audio/mpeg": ".mp3", "audio/mp3": ".mp3", "audio/wav": ".wav", "audio/x-wav": ".wav",
            "audio/flac": ".flac", "audio/ogg": ".ogg"}
    for public, headers in ((True, {}), (False, {"Authorization": f"Bearer {api_key()}"})):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "assign-cli/1", **headers})
            with urllib.request.urlopen(req, timeout=120) as r:
                ctype = r.headers.get("Content-Type", "").split(";")[0]
                data = r.read()
            if len(data) < 2000 or ctype.startswith(("text/", "application/json")):
                continue
            p = dest_dir / ("recording" + exts.get(ctype, ".flac"))
            p.write_bytes(data)
            return p, public
        except urllib.error.HTTPError:
            continue
    return None, False


def cmd_pull(a) -> int:
    row = score_call.lc_row(a.lc)
    dep = row["deploy"].split("→")[0].strip()
    ids = load_ids()
    if a.execution:
        e = wait_done(a.execution) if a.wait else api("GET", f"/executions/{a.execution}")
    else:
        aid = ids.get("agents", {}).get(dep)
        if not aid:
            raise SystemExit(f"{dep} has no agent id in bolna_agents.json (run deploy, or pass --execution)")
        e = find_execution(aid, a.hours, a.lc)
        e = wait_done(e["id"]) if a.wait or e.get("status") not in DONE else api("GET", f"/executions/{e['id']}")
    d = score_call.EVIDENCE / a.lc
    d.mkdir(parents=True, exist_ok=True)
    (d / "execution.json").write_text(json.dumps(e, ensure_ascii=False, indent=2), encoding="utf-8")
    rec_url = (e.get("telephony_data") or {}).get("recording_url") or ""
    rec_path, public = download_recording(rec_url, d) if rec_url else (None, False)
    created = e.get("created_at") or ""
    try:
        when = datetime.fromisoformat(created.replace("Z", "+00:00")).astimezone(IST)
    except ValueError:
        when = today_ist()
    dep_date = ids.get("deployed", {}).get(dep, {}).get("date_ist")
    if dep_date and dep_date != when.strftime("%Y-%m-%d"):
        print(f"WARN call date {when:%Y-%m-%d} != deployed current_date {dep_date}: date-dependent lines may be off")
    sc = score_call.record(
        a.lc, e.get("transcript") or "", execution=e.get("id", ""),
        recording=rec_url if public else "",
        when=when,
        extra={"duration_s": e.get("conversation_duration"), "status": e.get("status"),
               "recording_public": public, "recording_file": rec_path.name if rec_path else None,
               "hangup_by": (e.get("telephony_data") or {}).get("hangup_by"),
               "extracted_data": e.get("extracted_data")},
    )
    print(f"{a.lc} execution {e.get('id')} {e.get('status')} {e.get('conversation_duration')}s")
    print(f"   recording: {rec_path or 'not downloaded'} ({'public URL used' if public else 'needs Drive upload'})")
    score_call.print_score(sc)
    return 0 if sc["pass"] else 1


def cmd_rescore(_a) -> int:
    """Re-score every pulled call from its saved execution.json (no network); keeps recording links."""
    rc = 0
    for d in sorted(score_call.EVIDENCE.glob("LC-*")):
        ex, old_f = d / "execution.json", d / "score.json"
        if not ex.exists():
            continue
        e = json.loads(ex.read_text(encoding="utf-8"))
        old = json.loads(old_f.read_text(encoding="utf-8")) if old_f.exists() else {}
        rec_url = (e.get("telephony_data") or {}).get("recording_url") or ""
        try:
            when = datetime.fromisoformat((e.get("created_at") or "").replace("Z", "+00:00")).astimezone(IST)
        except ValueError:
            when = None
        keep = {k: old.get(k) for k in ("duration_s", "status", "recording_public", "recording_file", "hangup_by", "extracted_data")}
        sc = score_call.record(d.name, e.get("transcript") or "", execution=e.get("id", ""),
                               recording=rec_url if old.get("recording_public") else "", when=when, extra=keep)
        print(f"{d.name}: {sc['exit_expected']} / {sc['exit_actual']} {'PASS' if sc['pass'] else 'FAIL'}")
        rc |= not sc["pass"]
    return rc


def cmd_call(a) -> int:
    row = score_call.lc_row(a.lc)
    dep = row["deploy"].split("→")[0].strip()
    aid = load_ids().get("agents", {}).get(dep) or sys.exit(f"{dep} not deployed")
    now = today_ist()
    user_data = {"current_date": now.strftime("%Y-%m-%d"), "current_day": now.strftime("%A"),
                 "current_time": now.strftime("%H:%M"), "timezone": "Asia/Kolkata"}
    r = api("POST", "/call", {"agent_id": aid, "recipient_phone_number": a.to, "user_data": user_data})
    print(f"{a.lc}: {r}")
    if a.wait and r.get("execution_id"):
        a.execution, a.hours = r["execution_id"], 1
        return cmd_pull(a)
    return 0


def cmd_link(a) -> int:
    """Write public URLs into LINKS.md (F7). Per call, or one shared Drive folder for all scored calls."""
    lcs = [a.lc] if a.lc != "all" else sorted(p.name for p in score_call.EVIDENCE.glob("LC-*") if (p / "score.json").exists())
    for lc in lcs:
        vals = {}
        if a.recording:
            vals["recording"] = a.recording
        if a.transcript:
            vals["transcript"] = a.transcript
        if a.folder:
            sc = json.loads((score_call.EVIDENCE / lc / "score.json").read_text(encoding="utf-8"))
            if not sc.get("recording_public"):
                vals["recording"] = f"{a.folder} ({lc}/{sc.get('recording_file') or 'recording'})"
            vals["transcript"] = f"{a.folder} ({lc}/transcript.txt)"
        score_call.update_links(lc, vals)
        print(lc, vals)
    return 0


def cmd_report(_a) -> int:
    """work/SUBMISSION.md: one page for the PDF (platform, prompt pin, per-call result, minutes)."""
    header, rows = score_call.links_table()
    head = (RENDERED.parent.parent / "SYSTEM_PROMPT.md").read_text(encoding="utf-8")
    rev = head.split("<!-- rev ", 1)[1].split()[0] if "<!-- rev " in head else "?"
    lines = ["# SUBMISSION — Aangan Capital LAP voice agent", "",
             f"generated {today_ist():%Y-%m-%d %H:%M} IST · platform Bolna (Web Call), Sarvam saaras:v4 STT, "
             f"Sarvam Bulbul v3 TTS (priya / shubh), OpenAI {MODEL} temp 0.2 max_tokens {MAX_TOKENS}", "",
             f"Prompt: `work/SYSTEM_PROMPT.md` rev {rev} (live on all three agents; each call below shows the revision it ran on) · pasted text `work/scratch/rendered/prompt_bolna.txt` "
             f"sha256 `{sha256((RENDERED / 'prompt_bolna.txt').read_text(encoding='utf-8'))}`", "",
             "| LC | agent | prompt rev | expected | actual | auto checks | minutes | recording | transcript |",
             "|----|-------|------------|----------|--------|-------------|---------|-----------|------------|"]
    total, n = 0.0, 0
    for lc, cells in sorted(rows.items()):
        r = dict(zip(header, cells))
        f = score_call.EVIDENCE / lc / "score.json"
        if not f.exists():
            continue
        sc = json.loads(f.read_text(encoding="utf-8"))
        mins = (sc.get("duration_s") or 0) / 60
        total += mins
        n += 1
        bad = [k for k, v in sc["checks"].items() if not v]
        lines.append(f"| {lc} | {r['deploy']} | {r.get('prompt_rev', '')} | {sc['exit_expected']} | {sc['exit_actual']} | "
                     f"{'pass' if not bad else 'FAIL ' + ', '.join(bad)} | {mins:.1f} | {r['recording']} | {r['transcript']} |")
    hi = sum(1 for lc, c in rows.items() if (score_call.EVIDENCE / lc / "score.json").exists() and "HI" in dict(zip(header, c))["lang"])
    lines += ["", f"Scored calls with evidence: {n} (Hindi: {hi}) · total {total:.1f} min",
              "", "What broke and what changed: `work/RETROSPECTIVE.md`. Gate logic oracle: 44/44 scenarios "
              "(`work/scratch/oracle.py`, evidence_class oracle, not a substitute for the calls above)."]
    out = score_call.WORK / "SUBMISSION.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(out)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("render").set_defaults(fn=cmd_render)
    p = sub.add_parser("deploy")
    p.add_argument("agents", nargs="*", help=" ".join(DEPLOYS))
    p.set_defaults(fn=cmd_deploy)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    p = sub.add_parser("pull")
    p.add_argument("lc")
    p.add_argument("--execution", default="")
    p.add_argument("--hours", type=float, default=6)
    p.add_argument("--wait", action="store_true")
    p.set_defaults(fn=cmd_pull)
    p = sub.add_parser("call")
    p.add_argument("lc")
    p.add_argument("--to", required=True)
    p.add_argument("--wait", action="store_true")
    p.add_argument("--execution", default="")
    p.add_argument("--hours", type=float, default=1)
    p.set_defaults(fn=cmd_call)
    p = sub.add_parser("link")
    p.add_argument("lc", help="LC-xx or all")
    p.add_argument("--recording", default="")
    p.add_argument("--transcript", default="")
    p.add_argument("--folder", default="", help="public Drive folder URL holding LC-xx/ subfolders")
    p.set_defaults(fn=cmd_link)
    sub.add_parser("report").set_defaults(fn=cmd_report)
    sub.add_parser("rescore").set_defaults(fn=cmd_rescore)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
