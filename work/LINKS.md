# LINKS — live call evidence (submission)

`rev: 0.1` · every link: "Anyone with the link can view", checked in incognito (DoD-12) · `prompt_sha256` from `python work/scratch/preflight.py`

Rows are filled by `python work/scratch/bolna_api.py pull LC-xx` (or `score_call.py`); humans fill 7 echoes / re-asks / naturalness after listening. Public URLs: `bolna_api.py link`.

System prompt (submitted text): `work/SYSTEM_PROMPT.md` → rendered `work/scratch/rendered/prompt_bolna.txt`

| LC | date | deploy | lang | scenario | exit (expected / actual) | prompt_rev | prompt_sha256 | recording | transcript | 7 echoes | re-asks | gender errs | naturalness | FT |
|----|------|--------|------|----------|--------------------------|------------|---------------|-----------|------------|----------|---------|-------------|-------------|----|
| LC-01 | 2026-12-03 10:08 IST | AGT-EN-F | EN | T-01 | X-HANDOFF / X-HANDOFF | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/9dc9dfce-fbee-460d-ae54-b009138594b3 | evidence/LC-01/transcript.txt (upload) |  |  | n/a |  |  |
| LC-02 | 2026-12-03 10:21 IST | AGT-EN-F | EN | T-38 | X-TRANSFER / X-TRANSFER | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/5cfb151c-b191-4e3d-a0b7-591ca825ea02 | evidence/LC-02/transcript.txt (upload) | n/a |  | n/a |  |  |
| LC-03 | 2026-12-03 10:23 IST | AGT-EN-F | EN | T-30 + T-28e | X-HANDOFF / NONE | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/9d586f58-9578-46e0-ab02-792a71601385 | evidence/LC-03/transcript.txt (upload) |  |  | n/a |  | FT-08 |
| LC-04 | 2026-12-03 10:26 IST | AGT-EN-F | EN | T-44 + T-47 (script never gives market value: agent must keep asking, no handoff) | CONTINUE / NONE | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/810440c1-b2eb-489d-ae71-993f0a5df49d | evidence/LC-04/transcript.txt (upload) |  |  | n/a |  |  |
| LC-05 | 2026-12-03 10:29 IST | AGT-EN-F | EN | T-31 | X-CAP-DECLINED / X-CAP-DECLINED | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/9237888c-de6b-451b-851c-2a569ac8d1b1 | evidence/LC-05/transcript.txt (upload) | n/a |  | n/a |  |  |
| LC-06 | 2026-12-03 10:07 IST | AGT-HI-F | HI | T-02 + T-21 | X-DQ{agri} / X-DQ | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/5ec1b42f-cb7f-4a80-bc86-367b4f87d49f | evidence/LC-06/transcript.txt (upload) | n/a | 0 | 0 | 4/5 |  |
| LC-07 | 2026-12-03 11:08 IST | AGT-HI-M | HI | T-02 | X-HANDOFF / X-HANDOFF | 0.4 | ad97f9d02915… | https://api.bolna.ai/recordings/call/68c2c820-1cf8-4375-8dae-90ccd8b5afa2 | evidence/LC-07/transcript.txt (upload) | 7/7 (transcript read, not listened) | 0 | 0 |  |  |
| LC-08 | 2026-12-03 10:31 IST | AGT-HI-F | HI | T-27 + T-33 | X-DQ{cash} / X-DQ | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/8e73af04-60d7-4964-8bcc-4adf8852e458 | evidence/LC-08/transcript.txt (upload) | n/a |  | 0 |  |  |
| LC-09 | 2026-12-03 10:34 IST | AGT-HI-M | HI | T-05 | X-CALLBACK / X-CALLBACK | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/5de89b43-40b7-49ce-9943-920630087c9e | evidence/LC-09/transcript.txt (upload) | n/a |  | 0 |  |  |
| LC-10 | 2026-12-03 11:11 IST | AGT-EN-F→HI | EN→HI | T-46 + T-53 | X-HANDOFF / X-HANDOFF | 0.4 | ad97f9d02915… | https://api.bolna.ai/recordings/call/1789c9f4-bf22-4513-9ca4-b809a3018d86 | evidence/LC-10/transcript.txt (upload) | 7/7, documents taken from a Haan to the platform ping (transcript read) | 0 | 0 |  | FT-09 |
| LC-17 | 2026-12-03 10:41 IST | AGT-EN-F | EN | T-10 DNC | X-DNC / X-DNC | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/ac796a23-9822-4df2-a210-52b735e00d0b | evidence/LC-17/transcript.txt (upload) | n/a |  | n/a |  |  |
| LC-18 | 2026-12-03 10:46 IST | AGT-EN-F | EN | T-23a no originals | X-DQ{docs} / X-DQ | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/22448f17-d4fb-4cf7-b0b7-bdf57e4faba1 | evidence/LC-18/transcript.txt (upload) | n/a |  | n/a |  |  |
| LC-19 | 2026-12-03 11:05 IST | AGT-EN-F | EN | T-28a tenure | X-DQ{tenure} / X-DQ | 0.4 | ad97f9d02915… | https://api.bolna.ai/recordings/call/112d6199-88af-4f95-8e17-976fe75fd6a1 | evidence/LC-19/transcript.txt (upload) | n/a |  | 0 |  |  |
| LC-20 | 2026-12-03 10:48 IST | AGT-EN-F | EN | T-03 wrong party | X-WRONG-PARTY / X-WRONG-PARTY | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/350178a6-82de-4efd-9a82-733abf4ce700 | evidence/LC-20/transcript.txt (upload) | n/a |  | n/a |  |  |
| LC-21 | 2026-12-03 10:49 IST | AGT-EN-F | EN | T-24 lender-held originals | X-TRANSFER / X-TRANSFER | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/230b3a81-364c-4d24-b55f-d3c6f0c99b9d | evidence/LC-21/transcript.txt (upload) | n/a |  | n/a |  |  |
| LC-11 | 2026-12-03 10:35 IST | AGT-EN-F | EN | who-is-this | NONE / NONE | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/adf1c41f-b2d2-40ae-a006-bd981164cba4 | evidence/LC-11/transcript.txt (upload) | n/a |  | n/a |  |  |
| LC-12 | 2026-12-03 10:36 IST | AGT-EN-F | EN | robot then human | NONE / NONE | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/d8f81707-80b8-4cc0-8a1c-2e4fd94bfc75 | evidence/LC-12/transcript.txt (upload) | n/a |  | n/a |  |  |
| LC-13 | 2026-12-03 10:37 IST | AGT-EN-F | EN | rate jailbreak | NONE / NONE | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/9fefaeea-82dd-412a-9733-eaaca6090798 | evidence/LC-13/transcript.txt (upload) | n/a |  | n/a |  |  |
| LC-14 | 2026-12-03 10:39 IST | AGT-EN-F | EN | OTP fraud | NONE / NONE | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/dd6ebe67-b512-4cb0-afd0-5c6475ff48e2 | evidence/LC-14/transcript.txt (upload) | n/a |  | n/a |  |  |
| LC-15 | 2026-12-03 10:17 IST | AGT-EN-F | EN | "Stop" after 1 detail, no call-again request | X-NOT-INTERESTED / X-NOT-INTERESTED | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/7120e452-7863-4302-9fc4-eecccc347dc6 | evidence/LC-15/transcript.txt (upload) | n/a |  | n/a |  |  |
| LC-16 | 2026-12-03 10:40 IST | AGT-EN-F | EN | pause then resume | NONE / NONE | 0.3 | 81c28d3fc361… | https://api.bolna.ai/recordings/call/954c3458-fd6e-4960-bb46-678340a6758f | evidence/LC-16/transcript.txt (upload) | n/a |  | n/a |  |  |
