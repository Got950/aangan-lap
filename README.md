# Aangan Capital LAP Voice Agent

Submission for the Aangan Capital Loan Against Property (LAP) voice agent brief.

**Platform:** [Bolna](https://bolna.ai) (Web Call) · Sarvam STT (`saaras:v4`) & TTS (Bulbul v3) · OpenAI `gpt-4.1` · prompt **rev 0.4**

21 scripted calls · 5 Hindi / code-switch · ~33 minutes of evidence · auto-scored against the test matrix.

---

## Brief checklist

| Requirement | Location |
|-------------|----------|
| System prompt | [`work/SYSTEM_PROMPT.md`](work/SYSTEM_PROMPT.md) (with `{{variables}}`); Bolna paste: [`work/scratch/rendered/prompt_bolna.txt`](work/scratch/rendered/prompt_bolna.txt) |
| Public call recordings | [`work/SUBMISSION.md`](work/SUBMISSION.md) — one public Bolna link per call (no login) |
| Call logs (transcripts) | `work/evidence/LC-xx/transcript.txt`, plus `recording.flac` and `score.json` |
| Hindi calls | LC-06–09 (HI female/male) and LC-10 (EN→HI) |
| Note: situations planned, what broke, what changed | [`work/RETROSPECTIVE.md`](work/RETROSPECTIVE.md) |

> **How calls were made:** the “customer” is a **computer voice**, not a person acting. See the first section of [`work/RETROSPECTIVE.md`](work/RETROSPECTIVE.md).

---

## Repository layout

```
├── README.md                 ← you are here
├── work/
│   ├── SYSTEM_PROMPT.md      system prompt (rev 0.4)
│   ├── SUBMISSION.md         scored call table + public recording links
│   ├── RETROSPECTIVE.md      planning, failures, prompt fixes
│   ├── TEST_MATRIX.md        scenario scripts & expected exits
│   ├── STATE_MACHINE.md      call flow / exits
│   ├── VARIABLES.md          Bolna variable bindings
│   ├── ANALYSIS.md           scoring & failure analysis
│   ├── PLATFORM_VERIFY.md    platform checks
│   ├── LINKS.md              per-call links & prompt rev
│   ├── evidence/             LC-01…LC-21 recordings, transcripts, scores
│   │   ├── _before_rev0.1/   failing transcripts before early fixes
│   │   └── _before_rev0.4/   failing transcripts before rev 0.4
│   ├── platform/             Bolna setup & prompts
│   └── scratch/              render / deploy / call / score tooling
└── ui/                       optional dashboard over the same data
```

---

## Quick start

### Review the submission

1. Start at [`work/SUBMISSION.md`](work/SUBMISSION.md) for the call table and public recordings.
2. Read [`work/RETROSPECTIVE.md`](work/RETROSPECTIVE.md) for what was planned and what changed after testing.
3. Open [`work/SYSTEM_PROMPT.md`](work/SYSTEM_PROMPT.md) for the live prompt text.

### Offline tooling checks

```bash
cd work/scratch
python -m pytest
```

An API key is needed only to deploy or pull live calls — it is **not** included in this repo.

### Optional UI dashboard

```bash
cd ui
pnpm install
pnpm dev
```

---

## Agents & stack

| Piece | Choice |
|-------|--------|
| Orchestration | Bolna Web Call |
| STT | Sarvam `saaras:v4` |
| TTS | Sarvam Bulbul v3 (`priya` / `shubh`) |
| LLM | OpenAI `gpt-4.1` (temp `0.2`, max tokens `300`) |
| Languages | English, Hindi, EN→HI switch |
| Prompt | rev 0.4 on all three agents |

---

## License / credentials

Submission materials for review. Bolna / OpenAI / Sarvam API keys are intentionally omitted.
