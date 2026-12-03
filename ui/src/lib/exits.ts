/* Exit detection by anchor substring (same rule as work/scratch/promptlib.classify_exit). Detection only, no gate logic. */
import type { Anchors } from "./schemas";

const norm = (s: string) => s.toLowerCase().replace(/’/g, "'").replace(/\s+/g, " ");

export function detectExits(text: string, anchors: Anchors): string[] {
  const t = norm(text);
  return Object.entries(anchors)
    .filter(([, a]) => [a.EN, a.HI].some((core) => t.includes(norm(core))))
    .map(([id]) => id);
}

const COLOR: Record<string, string> = {
  "X-HANDOFF": "var(--vc-exit-handoff)",
  "X-DQ": "var(--vc-exit-dq)",
  "X-TRANSFER": "var(--vc-exit-transfer)",
  "X-CAP-DECLINED": "var(--vc-exit-cap)",
  "X-CALLBACK": "var(--vc-exit-callback)",
  "X-UNCLEAR": "var(--vc-exit-unclear)",
};

/** "X-DQ{agri}" -> "X-DQ" */
export const exitBase = (x: string) => x.replace(/\{.*\}$/, "").trim();
export const exitColor = (x: string) => COLOR[exitBase(x)] ?? "var(--vc-exit-other)";
