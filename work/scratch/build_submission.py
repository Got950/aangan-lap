"""Build the clean submission folder next to the repo, then zip it.

    python work/scratch/build_submission.py

Allow-list copy (keeps the repo layout so every path in the docs still resolves):
prompt, note, call table, per-call transcript + recording + score, design docs,
tools needed to reproduce, and the UI source. Never copied: logs, TTS media,
rendered agent bodies, execution.json (billing / numbers), .env, node_modules,
dist, test-results, caches. Fails if any .env value or key-shaped string is found.
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT.parent / "aangan-lap-submission"

FILES = [
    "work/SYSTEM_PROMPT.md", "work/RETROSPECTIVE.md", "work/SUBMISSION.md", "work/LINKS.md",
    "work/TEST_MATRIX.md", "work/STATE_MACHINE.md", "work/VARIABLES.md", "work/ANALYSIS.md",
    "work/PLATFORM_VERIFY.md",
    "work/platform/BOLNA_SETUP.md", "work/platform/call_cancellation_prompt.txt",
    "work/platform/extraction_prompt.txt",
    "work/scratch/rendered/prompt_bolna.txt",
]
SCRATCH_KEEP = re.compile(r"\.py$|^(scenarios|anchors)\.yaml$|^agent_config_expected\.json$"
                          r"|^bolna_agents\.json$|^pytest\.ini$")
EVIDENCE_KEEP = {"transcript.txt", "score.json", "recording.flac"}
UI_SKIP = {"node_modules", "dist", "test-results", ".agent_tmp", "playwright-report", ".vite"}
SKIP_SUFFIX = {".log", ".pyc", ".wav", ".mp3"}


def copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def env_values() -> list[str]:
    vals = []
    for f in [ROOT / ".env", ROOT / ".bolna.env"]:
        if f.exists():
            for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
                if "=" in line and not line.lstrip().startswith("#"):
                    v = line.split("=", 1)[1].strip().strip("'\"")
                    if len(v) >= 8:
                        vals.append(v)
    return vals


KEY_SHAPES = re.compile(rb"(bn-[0-9a-f]{20,}|sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{20,})")


def main() -> int:
    if OUT.exists():
        try:
            shutil.rmtree(OUT)
        except PermissionError:
            for p in list(OUT.iterdir()):
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    for rel in FILES:
        copy(ROOT / rel, OUT / rel)
    for f in (ROOT / "work/scratch").iterdir():
        if f.is_file() and SCRATCH_KEEP.search(f.name):
            copy(f, OUT / "work/scratch" / f.name)
    for f in (ROOT / "work/scratch/bindings").glob("*.json"):
        copy(f, OUT / "work/scratch/bindings" / f.name)
    for d in sorted((ROOT / "work/evidence").iterdir()):
        if not d.is_dir():
            continue
        for f in d.iterdir():
            if f.name in EVIDENCE_KEEP or d.name.startswith("_before"):
                copy(f, OUT / "work/evidence" / d.name / f.name)
    for f in (ROOT / "ui").rglob("*"):
        rel = f.relative_to(ROOT / "ui")
        if f.is_file() and not (set(rel.parts) & UI_SKIP) and f.suffix not in SKIP_SUFFIX:
            copy(f, OUT / "ui" / rel)
    copy(ROOT / "work/scratch/SUBMISSION_README.md", OUT / "README.md")

    secrets = env_values()
    bad = []
    for f in OUT.rglob("*"):
        if not f.is_file() or f.suffix == ".flac":
            continue
        data = f.read_bytes()
        if any(s.encode() in data for s in secrets) or KEY_SHAPES.search(data) or f.name.endswith(".env"):
            bad.append(str(f.relative_to(OUT)))
    if bad:
        print("SECRET SCAN FAIL:", *bad, sep="\n  ")
        return 1

    zip_path = shutil.make_archive(str(OUT), "zip", OUT.parent, OUT.name)
    files = [f for f in OUT.rglob("*") if f.is_file()]
    size = sum(f.stat().st_size for f in files)
    print(f"secret scan: clean ({len(secrets)} .env values + key patterns)")
    print(f"{OUT}  {len(files)} files  {size / 1e6:.1f} MB")
    print(f"{zip_path}  {Path(zip_path).stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
