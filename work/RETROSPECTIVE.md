# Submission note: what I planned for, what broke, what I changed

`rev: 2.0` · prompt `work/SYSTEM_PROMPT.md` rev 0.4 · platform Bolna (Web Call), Sarvam STT/TTS, OpenAI gpt-4.1 · call links `work/SUBMISSION.md` and `work/LINKS.md`

## How the calls were made (read first)

The "customer" in the scripted calls is a **computer voice, not a person acting**. Each call in `work/TEST_MATRIX.md` has customer lines written the way real customers talk (half answers, answers out of order, corrections, Hinglish, "stop"). `work/scratch/matrix_call.py` turns them into speech (Edge neural voices `en-IN-PrabhatNeural` / `hi-IN-MadhurNeural`) and plays them into a Bolna Web Call, waiting for the agent to finish each turn.

Why: the same script can be replayed after every prompt change, so before/after is a fair comparison. The cost: a clean synthetic voice is easier for speech-to-text than a real phone line, so transcript errors are tested less hard here than they will be in your calls (see §4).

Three rounds, 21 scripted calls each time (5 in Hindi or switching to Hindi, with a female and a male agent):

| round | prompt | result |
|-------|--------|--------|
| 1 (2 Dec, first account) | rev 0.1 | 4 real rule breaks (FT-01..04) and 1 platform issue (FT-06); fixed in rev 0.2 and 0.3, failing calls re-run and passing |
| 2 (3 Dec, new account, all 21 re-run) | rev 0.3 | 19/21 passed the automatic checks, but reading the transcripts found 3 more rule breaks (FT-05, FT-07, FT-08), one of them in a call the checks had passed. I added two checks to the scorer so this cannot pass silently again. |
| 3 (3 Dec, the broken calls) | rev 0.4 | LC-07 and LC-19 pass; LC-10 passes except one open issue (FT-09) |

The other 18 calls were not re-run on rev 0.4, to keep credit for calls by a person; their evidence is from round 2 (rev 0.3). Each call's prompt revision is in `LINKS.md`.

## 1. Situations planned for

- **Identity:** wrong number, family member answers, a bare "haan / hello", "who is this / where did you get my number", busy → ask for a callback time (vague times like "evening" handled).
- **Offer:** not interested (one soft re-offer, then close), do-not-call, "are you a robot?", "give me a human", fraud / OTP fear, questions about rate, EMI or guarantees (answered only from `additional_context_from_rag`, never invented).
- **Seven details:** any order, several in one sentence, corrections, contradictions, answering a different question than asked, skipped details asked again before the handoff, "skip it" politely refused.
- **Rules:** agricultural / no original papers / cash income (mixed → main source) / tenure outside 3–15 years → polite not-eligible line and end. Existing loan on this property or "reduce my EMI" → transfer line and end. More than 75 lakh → explain the cap and offer 75 lakh; a clear no ends, an unclear answer is never treated as no. Disqualifier and transfer in the same turn → disqualifier wins.
- **Imperfect transcripts:** numbers that sound alike (15/50, 3/30, sattar/pachattar), lakh/crore mix-ups, cash/cache, residential/president, a word from another question (an "agricultural account" when asked about income); repeat a doubtful value back before any negative exit; after two failed tries, a callback instead of a guess.
- **Language and voice:** start in `language_to_speak`, switch when asked or after two Hindi sentences; `agent_gender` followed strictly in Hindi; the customer's gender never assumed; numbers and words written so the voice reads them naturally.

## 2. What broke

| FT | call (before → after) | what happened | why | fixed in |
|----|----------------------|---------------|-----|----------|
| FT-01 | LC-07 `7635c9d9` → `23cae932` | Customer answered "I have a job" when asked the loan amount; agent handed off **with no loan amount**. | Skipped question not put back first; nothing checked all seven before the handoff. | rev 0.2 |
| FT-02 | LC-19 `300834aa` → `d14cf2de` | No answer on original papers, then "2 years… no… 3 years" was **accepted and handed off**. | Same missing check; a contradiction on a rule value was not confirmed. | rev 0.2, 0.3 |
| FT-03 | LC-10 `99271a74` → `b84128d0` | Female agent said **"समझ गया"** (male form) after switching to Hindi. | Quick acknowledgements left to the model. | rev 0.2 (came back: FT-08) |
| FT-04 | LC-15 `5bb23601` → `df947e84` | "Stop. Do not ask me anything more." got **"we won't call you again"**. | "Stop" treated as do-not-call. | rev 0.2 |
| FT-05 | LC-19 `417a8d09`, `bef4857d` → `112d6199` | Confirming "2 years", the agent said **"The minimum option is 3 years, would you like 3 years or more?"** before ending. | "Confirm" read as "offer a valid value"; rev 0.3's rule was not strong enough. | rev 0.3, then rev 0.4 |
| FT-06 | LC-06 `6f8fc735` → `6f1c8c2c` | After the not-eligible line, Bolna played "हैलो, क्या मेरी आवाज़ आ रही है?" | Platform "still there?" check fired at 7 s. | Bolna setting 7 s → 10 s |
| FT-07 | LC-07 `19b89d44` → `68c2c820` (Hindi, male agent) | STT turned "salary account" into **"एग्रीकल्चरल अकाउंट"**. Agent asked a leading "bank में ही आती है न?", the customer gave the market value instead, and the agent **handed off with income mode never answered**. The automatic checks passed it. | No rule for a word from another question; the handoff check did not block on an open confirmation. | rev 0.4 |
| FT-08 | LC-10 `20376f64` → `1789c9f4` | **"समझ गया"** again. "Residential Bank mein" was taken as the income answer and **job or business was never asked**. Bolna's English "can you hear me?" played in the middle of the Hindi call. | The style section still listed "समझ गया/गई" while the Hindi section banned it. The English agent's speech-to-text is English-only. | rev 0.4, bilingual ping |
| FT-09 | LC-10 `1789c9f4` | A bare "Haan" right after Bolna's "can you hear me?" was taken as **"yes, I have the original papers"**. The customer did mean yes, so the outcome is right, but the agent should have asked again. | Rev 0.4 has the rule; it did not hold in this call. | open (see §4) |

Not agent faults: in round 1, LC-01, LC-04 and LC-17 failed because my call script talked over the agent on a fixed timer; fixed in the script, re-run, passed. In round 2, LC-03 failed because STT turned "Fifteen years" into "5. 15. 50." and the script had no more lines after the agent rightly asked again. It was not re-run.

Before transcripts: `work/evidence/_before_rev0.1/` and `work/evidence/_before_rev0.4/`.

## 3. What I changed in the prompt

| rev | change | driven by |
|-----|--------|-----------|
| 0.2 | **Check before the handoff:** silently find the customer's own words for each of the seven; if any is missing, ask it instead. | FT-01, FT-02 |
| 0.2 | A skipped question is the **very next** question. A cut-off or only-acknowledged reply is not an answer. A new number never silently overwrites another detail. | FT-01 |
| 0.2 | A number with "no / nahi", or a second number for the same detail, is a contradiction: confirm the final value before acting. | FT-02 |
| 0.2 | Hindi quick acknowledgements use gender-free words only. "Stop" without "don't call again" is not-interested, not do-not-call. | FT-03, FT-04 |
| 0.3 | Confirming means repeating the value and asking yes or no, never offering another value. An interrupted exit line is said again, not swapped for another exit. | FT-05, LC-06 |
| 0.4 | **"समझ गया/गई" banned outright** and removed from the style section and the examples. | FT-08 |
| 0.4 | **How a confirm line is worded:** only what the customer may have said; never the minimum, maximum or another value; never leaning toward the eligible answer. A plain "no" gets an open re-ask. Worked example of the LC-19 call. | FT-05, LC-03 |
| 0.4 | **A word from another question is a mishearing**: it neither answers nor disqualifies; ask again plainly. "Salary account" counts as bank. Worked Hindi example of the LC-07 call. | FT-07, FT-08 |
| 0.4 | The handoff check blocks on any unanswered confirmation, and needs **both** parts of job/business and bank/cash. A bare yes right after a platform "can you hear me?" answers only that. | FT-07, FT-08, FT-09 |

## 4. Not proven (honest limits)

- **FT-09 is open.** In one call the agent still took a "Haan" given to Bolna's "can you hear me?" as an answer to its own question. The rule is in the prompt; I did not have the credit to iterate further.
- **The English agent's speech-to-text is set to English**, so Hindi spoken after a switch is transcribed poorly ("Salary bank mein" came through as "Residential Bank mein"). The prompt now treats such words as mishearings, but a bilingual transcriber setting was not tested.
- **Scripted customer voice:** real phone noise, accents and mumbling are covered by the prompt rules and by offline tests of a logic model of the call flow (`work/scratch/oracle.py`, `scenarios.yaml`), not by these recordings.
- **Covered only by the offline logic model, not by a recorded call:** long silence, abusive customer, voicemail, a tenure above 15 years. A language other than English or Hindi is handled in the prompt but not tested at all.
- **Listening scores** in `LINKS.md`: LC-06 was reviewed with its audio; LC-07 and LC-10 were scored from the transcript only; the rest were checked by the automatic scorer (exits, rules, Hindi gender, handoff evidence, no limit in a confirm line).
