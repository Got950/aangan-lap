# PLATFORM_VERIFY — V-01..V-18 results

`rev: 0.1` · register: PLAN §6.14.1 · rule: no LC-* live call before all P0 rows = pass or fallback recorded

| V | Pri | result | evidence (call id / screenshot) | config value | date | fallback used |
|---|-----|--------|---------------------------------|--------------|------|---------------|
| V-01 recipient_data keys substituted | P0 | pass | dc97abf3 welcome+pitch say Ananya, Aangan Capital, Rajesh ji | binding prefilled at deploy | 2026-12-02 | |
| V-02 blank var behaviour | P0 | | | | | |
| V-03 hostile var values | P1 | | | | | |
| V-04 call_terminate >= 600 | P0 | | | call_terminate 600 set; call was 38 s | | |
| V-05 max_tokens >= 240, exit lines complete | P0 | pass | dc97abf3 DQ sentence finished | max_tokens 300 | 2026-12-02 | |
| V-06 end-call mechanism, 0 premature ends | P0 | pass | dc97abf3 agent_ended_call after DQ; no question after | hangup_after_LLMCall | 2026-12-02 | |
| V-07 latency p50 <= 1.8 s | P1 | | | | | |
| V-08 model availability | P0 | pass | dc97abf3 agent replied | gpt-4.1 | 2026-12-02 | |
| V-09 STT fidelity + keywords | P1 | | | | | |
| V-10 TTS voice gender + HI naturalness | P1 | | | | | |
| V-11 recording + transcript public link | P0 | pass | GET recording URL 200 audio/flac, no auth | https://api.bolna.ai/recordings/call/dc97abf3-79f5-4c32-8687-9f1a9149ebab | 2026-12-02 | |
| V-12 trial calling mode | P0 | pass | Web Call via /web-call/session, 37.9 s | AGT-EN-F | 2026-12-02 | |
| V-13 current_* vs platform date | P1 | | | | | |
| V-14 fillers/backchannel off honoured | P1 | | | | | |
| V-15 extraction JSON fields | P1 | | | | | |
| V-16 Retell mapping (only if triggered) | P0* | | | | | |
| V-17 barge-in | P1 | | | | | |
| V-18 language/voice per agent | P0 | pass | EN agent, English lines, Ananya | Sarvam bulbul:v3 priya | 2026-12-02 | |

## Smoke S-01..S-03 (AGT-EN-F, not a LINKS row)

execution `dc97abf3-79f5-4c32-8687-9f1a9149ebab` · 37.9 s · hangup `agent_ended_call` · transcript `work/evidence/S-03/transcript.txt`

| Check | Result |
|-------|--------|
| S-01 | Partial. Injected "Hello?" was transcribed as "Yes." and overlapped the opening. |
| S-02 | Pass. Welcome names Ananya and Aangan Capital. After the name, "Thank you, Rajesh ji" and the offer. No rate. |
| S-03 | Pass. "It's agricultural land." then the DQ line "you don't meet the criteria for this offer at this time" and the agent hung up. No next question. |
