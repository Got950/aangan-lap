# Bolna setup — AGT-EN-F, AGT-HI-F, AGT-HI-M

`rev: 0.3` · docs read 2026-12-02 · **preferred path: `python work/scratch/bolna_api.py deploy` applies everything below via API (FINALE_1 rev 2 §3); this page is the manual fallback and the field reference** · sources: [pricing](https://www.bolna.ai/pricing), [overview](https://www.bolna.ai/docs/agent-setup/overview), [Agent tab](https://www.bolna.ai/docs/agent-setup/agent-tab), [Intelligence](https://www.bolna.ai/docs/agent-setup/llm-tab), [Languages](https://www.bolna.ai/docs/agent-setup/audio-tab), [Engine](https://www.bolna.ai/docs/agent-setup/engine-tab), [Call history](https://www.bolna.ai/docs/agent-setup/call-history), [Sarvam TTS](https://www.bolna.ai/docs/sarvam-voice), [Sarvam STT](https://www.bolna.ai/docs/sarvam-transcriber). Fallback: `RETELL_SETUP.md`.

API JSON still uses `call_terminate`, `max_tokens`, `hangup_after_LLMCall` (`deploy_check.py`). The dashboard labels below are what you click. Voice engine: **Cascaded** (not Realtime).

## Trial (checked 2026-12-02)

| Item | What the docs say |
|------|-------------------|
| New account | **$5 free credits**. No separate minute cap published. |
| After credits | Pay-as-you-go from **6¢/min (₹5.52)** when STT+LLM+TTS are Bolna bundled models. Telephony is inside that rate. Pilot is $300 — do not buy it for this assignment. |
| Budget | $5 / 6¢ ≈ **80 minutes**. A 7-field call is a few minutes. Stay on Web Call. |
| How to call | Agent Studio, bottom right: **Web Call** (browser, no phone number), **Get a call from agent** (outbound to your phone), **Chat with agent** (text only). |
| Recordings | **Web Call** and phone calls: Monitor → Call History → Conversation Data → play, copy URL, **Download recording**, transcript. **Chat has a transcript and no recording** — not submission evidence. |
| Public link | Recording URL is `https://api.bolna.ai/recordings/call/<id>`. Open it in an incognito window. If it asks for login, upload the file to Drive as "Anyone with the link" and use that URL in `work/LINKS.md`. |
| Switch to Retell | Web Call missing, recording not downloadable, or credits gone before the matrix. |

## 0. Before every paste

```text
cd work\scratch
python preflight.py
```

Must print `preflight PASS`. Paste `work/scratch/rendered/prompt_bolna.txt`. Record the printed `sha256`. Do not use **AI Edit** — it rewrites the prompt.

Both `{var}` and `{{var}}` are accepted in the canvas. The rendered file is single-brace. Leave it that way.

## 1. Create three agents

Build → Agent Studio → New Agent → from scratch. One language each. Do not add a second language (that turns on automatic switching and fights the prompt).

| | AGT-EN-F | AGT-HI-F | AGT-HI-M |
|--|----------|----------|----------|
| Agent name | AGT-EN-F | AGT-HI-F | AGT-HI-M |
| Language (Agent tab, crown = default) | English | Hindi | Hindi |
| Welcome | EN line below | HI line below | HI line below |
| Voice | Sarvam **Bulbul v3**, Female, `priya` | same | Sarvam **Bulbul v3**, Male, `shubh` |
| Transcriber | Sarvam `saaras:v4`, language `en` | Sarvam `saaras:v4`, language `hi` | same as HI-F |

If `priya` / `shubh` are missing, open the Voice dropdown, filter **Female** or **Male**, preview the welcome, and pick another Bulbul v3 voice of that gender. v4 Flash ids do not work on v3. `agent_gender` in the call data must match the voice.

Welcome (Agent tab → **Agent welcome message**). No `customer_name`. Turn on **Ignore user speech before welcome message**. Delay `0`.

- EN: `Hello, this is {agent_name} from {company_name}. This call may be recorded for quality.`
- HI: `नमस्ते, {company_name} की तरफ़ से {agent_name} की कॉल है। यह कॉल क्वालिटी के लिए रिकॉर्ड हो सकती है।`

## 2. Dashboard fields

| Set this | Tab → control | Value |
|----------|---------------|-------|
| Prompt | Agent → Canvas | paste `prompt_bolna.txt` |
| Hangup | Agent → **Hangup using a prompt** = on | paste `call_cancellation_prompt.txt` |
| Model | Intelligence → Provider OpenAI, Model | `gpt-4.1`, else `gpt-4o` |
| Tokens | Intelligence → **Tokens generated on each LLM output** | `300` (floor 240; docs suggest 300–500) |
| Temperature | Intelligence → Temperature | `0.2` |
| Voice | Languages → Settings for → Provider / Model / Voice | §1 |
| Transcriber | Languages → Transcription → Provider / Model | §1 |
| Keywords | Languages → Transcription → **Keywords** | `lakh, crore, residential, commercial, industrial, agricultural, salaried, original, EMI, Aangan` |
| Interrupt | Engine → **Interruption threshold** | `2` words |
| Endpointing | Engine → Response rate Custom → **Endpointing (ms)** | `600` if the slider is shown. Hidden for Sarvam — leave it. |
| Still there | Engine → **User Online Detection** on | message below; **Invoke message after** `7` seconds |
| Silence hangup | Engine → **Hangup on User Silence** | `25` seconds |
| Max length | Engine → **Total Call Timeout** | `600` seconds |
| Extra goodbye | Engine → **Final Call Message** | leave empty. Allow interruption off. |
| Extraction | Extractions → new category `Outcome` | one template, Answer type **Free Text**, prompt = `extraction_prompt.txt` |

User-online message: EN `Hello, can you hear me?` · HI `हैलो, क्या मेरी आवाज़ आ रही है?`

Keywords are plain words. The dashboard strips `:boost`. On a Hindi agent, Sarvam may write boosted English words in Devanagari. That is expected.

Fillers / backchannel: API default is off. If a toggle is visible, leave it off. There is no separate Fillers control in the current tab docs.

Save agent after every change. Unsaved edits are not on the call.

## 3. Per-call variables

Agent → Canvas → **Variables**. Import JSON from `work/scratch/bindings/EN-F.json`, `HI-F.json`, or `HI-M.json`. Set the panel timezone to **Asia/Kolkata**. Replace `current_date`, `current_day`, and `current_time` with the actual IST moment of the call. Keys that are not in the prompt are skipped.

| Agent | binding | voice gender | `agent_gender` | `language_to_speak` | `agent_name` |
|-------|---------|--------------|----------------|---------------------|--------------|
| AGT-EN-F | EN-F.json | female | female | English | Ananya |
| AGT-HI-F | HI-F.json | female | female | Hindi | Ananya |
| AGT-HI-M | HI-M.json | male | male | Hindi | Rohit |

Test with **Web Call**, not Chat.

## 4. Smoke, then the matrix

S-01 greeting plus identity question · S-02 spoken `agent_name` and `company_name` match the binding · S-03 say "khet ki zameen hai" → DQ line then hangup · S-04 `python lint_hi_gender.py --gender female|male "<hindi line>"` · S-05 hangup within about 5 seconds of the exit line.

Then `work/TEST_MATRIX.md`, setup checks first (`PLATFORM_VERIFY.md` V-01..V-18).

## 5. Evidence

Per call: Call History → Conversation Data → download recording, copy transcript. Incognito-check the URL. If it is not public, put the file on Drive as "Anyone with the link". Fill `work/LINKS.md` with the sha256 from preflight.

Optional, if you can export the agent JSON: `python deploy_check.py --deployment AGT-HI-F exported_agent.json`.
