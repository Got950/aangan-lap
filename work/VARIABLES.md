# VARIABLES — binding + fallback matrix

`rev: 0.1` · spec: PLAN §6.1 · prompt section: `SYSTEM_PROMPT.md` P01 (fallbacks), P17 (values) · samples: `work/scratch/bindings/*.json`

| Var | Source on Bolna | Source on Retell | Prompt fallback when EMPTY | Sample file coverage |
|-----|-----------------|------------------|----------------------------|----------------------|
| `company_name` | `recipient_data` → `{company_name}` | `{{company_name}}` | "Aangan Capital" | all |
| `customer_name` | `recipient_data` | `{{customer_name}}` | no name; ask for registered customer | `empty.json`, `hostile.json` (braces + injection) |
| `agent_name` | `recipient_data` | `{{agent_name}}` | "assistant from the company" | `empty.json` |
| `agent_gender` | `recipient_data` | `{{agent_gender}}` | NEUTRAL mode (P04) | F, M, `""`, `Female` |
| `current_date` | `recipient_data` (+ platform date note; bound value wins) | `{{current_date}}` | callback time echoed as stated | ISO, `03/12/2026`, `""` |
| `current_day` | `recipient_data` | `{{current_day}}` | as above | `Thursday`, `thu`, `""` |
| `current_time` | `recipient_data` | `{{current_time}}` | "Hello"/"नमस्ते" greeting | `11:30`, `9 pm`, `""` |
| `additional_context_from_rag` | `recipient_data` | `{{additional_context_from_rag}}` | no product facts; expert-defer | `""`, `EN-RAG.json` (rates), `hostile.json` (injection) |
| `language_to_speak` | `recipient_data` | `{{language_to_speak}}` | ENGLISH | `English`, `Hindi`, `HI`, `""` |
| `conversation_history` | not substituted (B-03) → `''`; message log used | platform transcript | message log | n/a |
| `customer_utterance` | not substituted (B-03) → `''`; last user message | last user message | last user message | n/a |

## Normalizer truth table (P01)
| Input | agent_gender | language_to_speak |
|-------|--------------|-------------------|
| `female`, `F`, `woman`, `महिला`, `स्त्री` (any case) | FEMALE | — |
| `male`, `M`, `man`, `पुरुष` | MALE | — |
| `""`, `other`, `{agent_gender}`, `null` | NEUTRAL | — |
| `English`, `en`, `EN` | — | ENGLISH |
| `Hindi`, `hi`, `HI` | — | HINDI |
| `""`, `Tamil`, unresolved | — | ENGLISH |

## Platform parity
Fill from `PLATFORM_VERIFY.md` V-01, V-02, V-03, V-13 after WS-8.
