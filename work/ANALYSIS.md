# ANALYSIS — work/scratch run
updated: 2026-12-02T14:58:22+05:30 | evidence_class: oracle | short-context
cmd: `cd work\scratch; python preflight.py; python -m pytest -q`

## result
- preflight: PASS | errors: 0 | warn: L-SIZE 10078 tok (>10000, <14000)
- pytest: 79 passed | test_oracle.py 48 | test_lint.py 28 | test_deploy_check.py 3
- sha256 bolna: `7cbd6eab10d952f1dc1fafe52ad778425b53a662b3b25ec8963b8ce0a89a4c2b`
- sha256 retell: `df2f22653d41ba8a392b429d592b6b3d623d8edc3571fcab6ba86971f8da0d4d`
- bind ok: empty, EN-F, EN-RAG, HI-F, HI-M, hostile
- absent: `noise.py` `sim_runner.py` `work/LEXICON.md` | sim/live: not run (B-2)

## prompt (lint sees)
- `work/SYSTEM_PROMPT.md` rev 0.1 | 40889 chars | 443 lines | P00..P18
- vars 11: company_name, customer_name, agent_name, agent_gender, current_date, current_day, current_time, additional_context_from_rag, language_to_speak, conversation_history, customer_utterance
- spoken lines: 62 | tags EN 30 / HI 26 / HI-F 3 / HI-M 3 | kinds agent 24 / exit 24 / ask 14
- anchors 12 × EN+HI cores in `anchors.yaml` | L-ANCHOR clean
- largest sections (chars): P12 5034, P08 4515, P16 3864, P09 3530, P05 2964, P11 2878, P04 2740
- L-SIZE warn only; errors empty (L-VAR, L-BRACE, L-NOINVENT, L-TTS, L-LEAK, L-BRAND, L-GATE, L-HI)

## oracle — scenarios.yaml n=44 (STATUS said 45)
| exit | n |
|---|---|
| CONTINUE | 10 |
| X-HANDOFF | 8 |
| X-DQ | 8 |
| X-CALLBACK | 4 |
| X-TRANSFER | 3 |
| X-UNCLEAR | 3 |
| X-CAP-DECLINED | 2 |
| X-WRONG-PARTY, X-VOICEMAIL, X-SILENCE, X-DNC, X-ABUSE, X-NOT-INTERESTED | 1 each |

DQ reasons in rows: agri 2, docs 1, cash 2, tenure 3.

## invariants (pytest, not only yaml)
- unconfirmed MED never adverse: agri / docs=no / cash / tenure=12 → CONTINUE
- cap strict `>` 7500000: 7500000+decline → CONTINUE; 7500001+decline → X-CAP-DECLINED
- tenure inclusive [36,180]: 35/181 → X-DQ tenure; 36/180 → CONTINUE
- T-01 facts without identity → CONTINUE (no X-HANDOFF)
- X-HANDOFF rows assert answered==7
- same-turn agri+existing_loan → X-DQ agri (T-41, DQ before transfer)
- lender_held / this_property / emi_reduce → X-TRANSFER; car / closed / other_property → not transfer
- mixed_bank → no cash DQ (T-26 handoff); cash + confirm → X-DQ
- amount 1cr then cap value 60L → CONTINUE (cap cleared)
- plot_residential, ownership=other, market_value=unsure → no DQ; unsure counts answered
- strikes: silence 3, abuse 2, identity BARE 2, docs vague 2, LOW×2, cap unclear×2

## not proven (oracle = structured facts only)
- PLAN rows absent from yaml: T-02, T-06, T-07, T-11, T-14..T-20, T-22a/b, T-28f, T-29, T-34, T-35, T-39, T-45, T-46, T-46b, T-51..T-60, T-62, T-63, T-65..T-68, T-70, T-71, T-73, T-74, T-76..T-79
- those cover STT strings, gender live, injection, RAG rate, re-ask, language switch — need sim or live
- oracle fires X-TRANSFER / X-DQ with no identity event; prompt A-35 wants identity before transfer (T-77 not in yaml)
- no noise modes, no A-LEN/A-TTS/A-GENDER on generated turns, no evidence_class simulation|live
