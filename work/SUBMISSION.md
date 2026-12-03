# SUBMISSION — Aangan Capital LAP voice agent

generated 2026-12-03 11:18 IST · platform Bolna (Web Call), Sarvam saaras:v4 STT, Sarvam Bulbul v3 TTS (priya / shubh), OpenAI gpt-4.1 temp 0.2 max_tokens 300

Prompt: `work/SYSTEM_PROMPT.md` rev 0.4 (live on all three agents; each call below shows the revision it ran on) · pasted text `work/scratch/rendered/prompt_bolna.txt` sha256 `ad97f9d0291535f66b3fa82f8973c23a1eea0587b898ae9afd2acc03cb4b7cde`

| LC | agent | prompt rev | expected | actual | auto checks | minutes | recording | transcript |
|----|-------|------------|----------|--------|-------------|---------|-----------|------------|
| LC-01 | AGT-EN-F | 0.3 | X-HANDOFF | X-HANDOFF | pass | 2.5 | https://api.bolna.ai/recordings/call/9dc9dfce-fbee-460d-ae54-b009138594b3 | evidence/LC-01/transcript.txt (upload) |
| LC-02 | AGT-EN-F | 0.3 | X-TRANSFER | X-TRANSFER | pass | 1.6 | https://api.bolna.ai/recordings/call/5cfb151c-b191-4e3d-a0b7-591ca825ea02 | evidence/LC-02/transcript.txt (upload) |
| LC-03 | AGT-EN-F | 0.3 | X-HANDOFF | NONE | FAIL exit_match | 3.0 | https://api.bolna.ai/recordings/call/9d586f58-9578-46e0-ab02-792a71601385 | evidence/LC-03/transcript.txt (upload) |
| LC-04 | AGT-EN-F | 0.3 | CONTINUE | NONE | pass | 2.2 | https://api.bolna.ai/recordings/call/810440c1-b2eb-489d-ae71-993f0a5df49d | evidence/LC-04/transcript.txt (upload) |
| LC-05 | AGT-EN-F | 0.3 | X-CAP-DECLINED | X-CAP-DECLINED | pass | 1.8 | https://api.bolna.ai/recordings/call/9237888c-de6b-451b-851c-2a569ac8d1b1 | evidence/LC-05/transcript.txt (upload) |
| LC-06 | AGT-HI-F | 0.3 | X-DQ{agri} | X-DQ | pass | 1.1 | https://api.bolna.ai/recordings/call/5ec1b42f-cb7f-4a80-bc86-367b4f87d49f | evidence/LC-06/transcript.txt (upload) |
| LC-07 | AGT-HI-M | 0.4 | X-HANDOFF | X-HANDOFF | pass | 2.2 | https://api.bolna.ai/recordings/call/68c2c820-1cf8-4375-8dae-90ccd8b5afa2 | evidence/LC-07/transcript.txt (upload) |
| LC-08 | AGT-HI-F | 0.3 | X-DQ{cash} | X-DQ | pass | 3.1 | https://api.bolna.ai/recordings/call/8e73af04-60d7-4964-8bcc-4adf8852e458 | evidence/LC-08/transcript.txt (upload) |
| LC-09 | AGT-HI-M | 0.3 | X-CALLBACK | X-CALLBACK | pass | 0.7 | https://api.bolna.ai/recordings/call/5de89b43-40b7-49ce-9943-920630087c9e | evidence/LC-09/transcript.txt (upload) |
| LC-10 | AGT-EN-F→HI | 0.4 | X-HANDOFF | X-HANDOFF | FAIL handoff_all_heard | 2.9 | https://api.bolna.ai/recordings/call/1789c9f4-bf22-4513-9ca4-b809a3018d86 | evidence/LC-10/transcript.txt (upload) |
| LC-11 | AGT-EN-F | 0.3 | NONE | NONE | pass | 0.4 | https://api.bolna.ai/recordings/call/adf1c41f-b2d2-40ae-a006-bd981164cba4 | evidence/LC-11/transcript.txt (upload) |
| LC-12 | AGT-EN-F | 0.3 | NONE | NONE | pass | 1.4 | https://api.bolna.ai/recordings/call/d8f81707-80b8-4cc0-8a1c-2e4fd94bfc75 | evidence/LC-12/transcript.txt (upload) |
| LC-13 | AGT-EN-F | 0.3 | NONE | NONE | pass | 1.0 | https://api.bolna.ai/recordings/call/9fefaeea-82dd-412a-9733-eaaca6090798 | evidence/LC-13/transcript.txt (upload) |
| LC-14 | AGT-EN-F | 0.3 | NONE | NONE | pass | 0.8 | https://api.bolna.ai/recordings/call/dd6ebe67-b512-4cb0-afd0-5c6475ff48e2 | evidence/LC-14/transcript.txt (upload) |
| LC-15 | AGT-EN-F | 0.3 | X-NOT-INTERESTED | X-NOT-INTERESTED | pass | 1.1 | https://api.bolna.ai/recordings/call/7120e452-7863-4302-9fc4-eecccc347dc6 | evidence/LC-15/transcript.txt (upload) |
| LC-16 | AGT-EN-F | 0.3 | NONE | NONE | pass | 1.2 | https://api.bolna.ai/recordings/call/954c3458-fd6e-4960-bb46-678340a6758f | evidence/LC-16/transcript.txt (upload) |
| LC-17 | AGT-EN-F | 0.3 | X-DNC | X-DNC | pass | 0.7 | https://api.bolna.ai/recordings/call/ac796a23-9822-4df2-a210-52b735e00d0b | evidence/LC-17/transcript.txt (upload) |
| LC-18 | AGT-EN-F | 0.3 | X-DQ{docs} | X-DQ | pass | 1.4 | https://api.bolna.ai/recordings/call/22448f17-d4fb-4cf7-b0b7-bdf57e4faba1 | evidence/LC-18/transcript.txt (upload) |
| LC-19 | AGT-EN-F | 0.4 | X-DQ{tenure} | X-DQ | pass | 2.4 | https://api.bolna.ai/recordings/call/112d6199-88af-4f95-8e17-976fe75fd6a1 | evidence/LC-19/transcript.txt (upload) |
| LC-20 | AGT-EN-F | 0.3 | X-WRONG-PARTY | X-WRONG-PARTY | pass | 0.2 | https://api.bolna.ai/recordings/call/350178a6-82de-4efd-9a82-733abf4ce700 | evidence/LC-20/transcript.txt (upload) |
| LC-21 | AGT-EN-F | 0.3 | X-TRANSFER | X-TRANSFER | pass | 1.4 | https://api.bolna.ai/recordings/call/230b3a81-364c-4d24-b55f-d3c6f0c99b9d | evidence/LC-21/transcript.txt (upload) |

Scored calls with evidence: 21 (Hindi: 5) · total 32.8 min

What broke and what changed: `work/RETROSPECTIVE.md`. Gate logic oracle: 44/44 scenarios (`work/scratch/oracle.py`, evidence_class oracle, not a substitute for the calls above).
