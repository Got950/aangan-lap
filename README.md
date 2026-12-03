# Aangan Capital LAP voice agent: submission

Platform: Bolna (Web Call) · Sarvam STT and TTS · OpenAI gpt-4.1 · prompt rev 0.4

| What the brief asks for | Where it is |
|-------------------------|-------------|
| System prompt text | `work/SYSTEM_PROMPT.md` (source with `{{variables}}`); exactly as pasted into Bolna: `work/scratch/rendered/prompt_bolna.txt` |
| Public call recordings | `work/SUBMISSION.md`, one row per call: each recording is a public Bolna link (no login) |
| Call logs (transcripts) | `work/evidence/LC-xx/transcript.txt`, plus the audio as `recording.flac` and the automatic score as `score.json` |
| At least one Hindi call | LC-06, LC-07, LC-08, LC-09 (Hindi, female and male agents) and LC-10 (English switching to Hindi) |
| Short note: situations planned for, changes after testing | `work/RETROSPECTIVE.md` |

Please read the first section of `work/RETROSPECTIVE.md`: the customer in the scripted calls is a computer voice, not a person acting.

Other folders:
- `work/evidence/_before_rev0.1/` and `_before_rev0.4/`: transcripts of the calls that failed before each round of prompt fixes (the "before" side of the note).
- `work/TEST_MATRIX.md`, `STATE_MACHINE.md`, `VARIABLES.md`, `ANALYSIS.md`, `PLATFORM_VERIFY.md`: test plan, call flow, variable handling and platform checks.
- `work/platform/`: Bolna settings used.
- `work/scratch/`: tools that render, deploy, call and score (`python -m pytest` runs the offline checks). An API key is needed only to deploy or pull calls and is not included.
- `ui/`: optional dashboard over the same data (`pnpm install`, `pnpm dev`).
