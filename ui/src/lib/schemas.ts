/* zod contracts for ui/public/data/*.json (PLAN §6.13). Invalid file -> error banner, no partial render (DoD-18). */
import { z } from "zod";

export const EXIT_IDS = [
  "X-HANDOFF", "X-DQ", "X-TRANSFER", "X-CAP-DECLINED", "X-CALLBACK", "X-WRONG-PARTY",
  "X-NOT-INTERESTED", "X-DNC", "X-UNCLEAR", "X-SILENCE", "X-VOICEMAIL", "X-ABUSE",
] as const;
export type ExitId = (typeof EXIT_IDS)[number];

export const MetaSchema = z.object({
  generated: z.string(),
  prompt_rev: z.string(),
  sim_available: z.boolean(),
  sim_note: z.string(),
});

export const LintIssueSchema = z.object({ rule: z.string(), sev: z.enum(["error", "warn", "info"]), msg: z.string() });

export const PromptSchema = z.object({
  rev: z.string(),
  tokens: z.number().nullable(),
  sha256_bolna: z.string(),
  sha256_retell: z.string(),
  sections: z.array(z.object({ id: z.string().regex(/^P\d\d$/), title: z.string(), text: z.string() })).min(1),
  lint: z.array(LintIssueSchema),
});

export const AnchorsSchema = z.record(z.string(), z.object({ EN: z.string(), HI: z.string() }));

export const MatrixRowSchema = z.object({
  id: z.string(),
  cat: z.string(),
  lang: z.string(),
  behavior: z.string(),
  path: z.string(),
  exit: z.string(),
  assertion: z.string(),
  gate_critical: z.boolean(),
  oracle: z
    .object({ expected: z.string(), actual: z.string(), reason: z.string(), answered: z.number(), pass: z.boolean() })
    .nullable(),
});
export const MatrixSchema = z.array(MatrixRowSchema);

export const CallSchema = z.object({
  lc_id: z.string(),
  date: z.string(),
  deploy: z.string(),
  lang: z.string(),
  scenario: z.string(),
  exit_expected: z.string(),
  exit_actual: z.string(),
  prompt_rev: z.string(),
  prompt_sha256: z.string(),
  recording_url: z.string(),
  transcript_url: z.string(),
  checks: z.record(z.string(), z.string()),
  ft_ids: z.array(z.string()),
  status: z.enum(["planned", "recorded"]),
  evidence_class: z.literal("live"),
});
export const CallsSchema = z.array(CallSchema);

export const FtSchema = z.array(
  z.object({ FT: z.string(), evidence_class: z.enum(["live", "simulation"]) }).catchall(z.string()),
);

export const SimReportSchema = z.object({
  run_id: z.string().nullable(),
  model: z.string().nullable(),
  params: z.record(z.string(), z.unknown()),
  seeds: z.array(z.number()),
  noise_modes: z.array(z.string()),
  rows: z.array(z.unknown()),
  evidence_class: z.literal("simulation"),
});

const Row = z.record(z.string(), z.string());
export const VariablesSchema = z.object({
  vars: z.array(z.string()).length(11),
  binding: z.array(Row),
  normalizer: z.array(Row),
  presets: z.record(z.string(), z.object({ values: z.record(z.string(), z.string()), rendered: z.string() })),
  targets: z.object({ bolna: z.string(), retell: z.string() }),
});

const Doc = z.object({ path: z.string(), markdown: z.string() });
export const DocsSchema = z.object({ retro: Doc, plan: Doc, status: Doc });

export type Meta = z.infer<typeof MetaSchema>;
export type Prompt = z.infer<typeof PromptSchema>;
export type Anchors = z.infer<typeof AnchorsSchema>;
export type MatrixRow = z.infer<typeof MatrixRowSchema>;
export type Call = z.infer<typeof CallSchema>;
export type Ft = z.infer<typeof FtSchema>;
export type Variables = z.infer<typeof VariablesSchema>;
export type Docs = z.infer<typeof DocsSchema>;
export type SimReport = z.infer<typeof SimReportSchema>;
