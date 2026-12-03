import { exitColor } from "../../lib/exits";
import { EXIT_IDS } from "../../lib/schemas";

type Tone = "success" | "warning" | "error" | "neutral" | "brand";
const TONE: Record<Tone, string> = {
  success: "var(--vc-success)",
  warning: "var(--vc-warning)",
  error: "var(--vc-error)",
  neutral: "var(--vc-text-3)",
  brand: "var(--vc-brand-600)",
};

/** Status is always colour + text (kit don'ts, a11y). */
export function StatusPill({ tone, children, pulse }: { tone: Tone; children: string; pulse?: boolean }) {
  return (
    <span className="vc-pill">
      <span className="vc-dot" style={{ background: TONE[tone] }} data-pulse={pulse || undefined} aria-hidden />
      {children}
    </span>
  );
}

/** Exit id pill; unknown id (not in terminal set) -> UNKNOWN in error tone, never coerced (§6.13 fail-safe). */
export function ExitPill({ exit }: { exit: string }) {
  if (!exit) return <span className="vc-faint">—</span>;
  const base = exit.replace(/\{.*\}$/, "").trim();
  if (base === "CONTINUE") return <StatusPill tone="neutral">CONTINUE</StatusPill>;
  if (!(EXIT_IDS as readonly string[]).includes(base)) {
    return (
      <span className="vc-pill" title={`unknown exit "${exit}" — file an FT`}>
        <span className="vc-dot" style={{ background: "var(--vc-error)" }} aria-hidden />
        UNKNOWN
      </span>
    );
  }
  return (
    <span className="vc-pill vc-mono">
      <span className="vc-dot" style={{ background: exitColor(exit) }} aria-hidden />
      {exit}
    </span>
  );
}

export function EvidencePill({ cls }: { cls: "live" | "simulation" | "oracle" }) {
  const tone: Tone = cls === "live" ? "success" : cls === "oracle" ? "brand" : "warning";
  return <StatusPill tone={tone}>{cls}</StatusPill>;
}

/** PLAN §12.2 expected-outcome text: exit ids render as pills, free text (continue, per facts …) stays text. */
export function ExpectedExit({ text }: { text: string }) {
  const parts = text.split(/(X-[A-Z-]+(?:{[^}]*})?)/g).filter(Boolean);
  if (parts.length === 1 && /^X-/.test(parts[0]!)) return <ExitPill exit={parts[0]!} />;
  return (
    <span className="vc-expected">
      {parts.map((p, i) => (/^X-/.test(p) ? <ExitPill key={i} exit={p} /> : <span key={i} className="vc-muted">{p}</span>))}
    </span>
  );
}
