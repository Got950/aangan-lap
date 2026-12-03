# STATE_MACHINE — states, guards, exits, invariants

`rev: 0.1` · spec: PLAN §6.3–6.5, A-01..A-37 · prompt: P05 (flow), P11 (gates), P12 (exits), P15 (global) · executable reference: `work/scratch/oracle.py`

## States → transitions
| State | Event / guard | Next | Prompt § |
|-------|---------------|------|----------|
| OPENING | no assistant turn in log | speak greeting + disclosure + identity Q → VERIFY_ID | P05.1, P06 |
| OPENING | welcome already in log | VERIFY_ID (no re-greet) | P05.1 (A-28) |
| VERIFY_ID | explicit confirm | AVAIL_CHECK | P05.2 (A-23) |
| VERIFY_ID | bare ack ×1 / ×2 | re-ask / X-CALLBACK{identity} | P05.2 |
| VERIFY_ID | wrong number | X-WRONG-PARTY | P05.2 |
| VERIFY_ID | third party | CALLBACK_CAPTURE (no offer) | P05.2 |
| VERIFY_ID | adverse trigger before confirm | confirm identity first | P11 (A-35) |
| AVAIL_CHECK | ok / implicit ok | PITCH | P05.3 |
| AVAIL_CHECK | busy | CALLBACK_CAPTURE | P05.3 (A-27, A-36) |
| PITCH | proceed | COLLECT.ASK(f1) | P05.4, P07 |
| PITCH | refuse ×1 / ×2 | soft re-offer / X-NOT-INTERESTED | P15 (A-11) |
| COLLECT.ASK | value HIGH | record, reflect, next missing f | P10 |
| COLLECT.ASK | value MED on gate field | CONFIRM_BACK | P09 |
| COLLECT.ASK | value LOW ×2 | X-UNCLEAR{field} | P09 (A-14) |
| COLLECT.ASK | amount > 75 lakh | CAP_CONSENT (blocks other asks) | P11 |
| CAP_CONSENT | yes / new amount ≤ cap / no / unclear ×2 | ASK / ASK / X-CAP-DECLINED / X-UNCLEAR{cap} | P11 (A-08) |
| COLLECT.* | DQ predicate on HIGH/confirmed | X-DQ{reason} | P11 |
| COLLECT.* | transfer predicate | X-TRANSFER | P11 (A-09) |
| COLLECT.* | customer question | ANSWER_Q → resume same field | P14 |
| COLLECT.* | hold request | short ack → resume | P14 (A-32) |
| AUDIT | any f missing | ASK(f) | P05.6, P10 |
| AUDIT | 7 answered ∧ ¬DQ ∧ ¬TRANSFER ∧ cap∈{NA,ACCEPTED} ∧ no pending confirm | X-HANDOFF | P11 |
| any | DNC / abuse ×2 / voicemail / silence ×3 / wrong party / busy | X-DNC / X-ABUSE / X-VOICEMAIL / X-SILENCE / X-WRONG-PARTY / CALLBACK_CAPTURE | P15 |
| X-* | customer speaks again | ≤ 8-word goodbye (DNC honoured) | P12 (A-24) |

## Precedence
same turn DQ ∧ TRANSFER → DQ (A-01) · across turns first exit wins (A-02) · CAP_PENDING blocks asks, not DQ/TRANSFER · no handoff with pending confirm · adverse exits need HIGH/confirmed (I-5).

## Exits (anchor cores: `work/scratch/anchors.yaml`)
X-HANDOFF · X-DQ{agri,docs,cash,tenure} · X-TRANSFER · X-CAP-DECLINED · X-CALLBACK{time,identity,third_party,language} · X-WRONG-PARTY · X-NOT-INTERESTED · X-DNC · X-UNCLEAR{field,cap,identity} · X-SILENCE · X-VOICEMAIL · X-ABUSE

## Invariants (tested in `test_oracle.py` where marked)
I-1 handoff ⇒ 7 answered [test] · I-2 no question after X-* · I-3 no re-ask · I-4 DQ immutable · I-5 MED never adverse [test] · I-6 ≤ 1 question/turn · I-7 no offer detail before identity [test: no handoff w/o identity] · I-8 never invent (lint L-NOINVENT)

## Reachability
Every X-* reachable: oracle rows T-01, T-21, T-24, T-31, T-05, T-03, T-13, T-10, T-32, T-09, T-08, T-12 (see `scenarios.yaml`).
