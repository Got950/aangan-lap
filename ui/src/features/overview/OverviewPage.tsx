import { useMemo, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip as RTooltip, XAxis, YAxis } from "recharts";
import { Link } from "react-router";
import { Page } from "../../app/Shell";
import { Card } from "../../components/ui/Card";
import { LegendPill, SegmentedChips } from "../../components/ui/Chips";
import { NoticeStrip, QueryGate } from "../../components/ui/Feedback";
import { useCalls, useFt, useMatrix, useMeta, usePrompt } from "../../lib/api";
import { exitBase } from "../../lib/exits";
import { EXIT_IDS } from "../../lib/schemas";

const SERIES = [
  { key: "oracle", label: "Oracle expected", color: "var(--vc-brand-600)" },
  { key: "live", label: "Live actual", color: "var(--vc-success)" },
] as const;

export function OverviewPage() {
  const matrix = useMatrix();
  const calls = useCalls();
  const ft = useFt();
  const prompt = usePrompt();
  const meta = useMeta();
  const [scope, setScope] = useState<"All" | "Gate-critical">("All");
  const [on, setOn] = useState<Record<string, boolean>>({ oracle: true, live: true });

  return (
    <Page title="Overview">
      <QueryGate queries={[matrix, calls, ft, prompt, meta]}>
        {() => {
          const rows = matrix.data!.filter((r) => r.oracle && (scope === "All" || r.gate_critical));
          const pass = rows.filter((r) => r.oracle!.pass).length;
          const recorded = calls.data!.filter((c) => c.status === "recorded");
          const liveOk = recorded.filter((c) => c.exit_actual && exitBase(c.exit_actual) === exitBase(c.exit_expected)).length;
          const sev = ["S1", "S2", "S3"].map((s) => ({ s, n: ft.data!.filter((f) => f.sev === s && f.status !== "closed").length }));
          const errors = prompt.data!.lint.filter((l) => l.sev === "error").length;
          return (
            <>
              <NoticeStrip lead="Evidence classes">
                oracle = expected exits from the reference gate evaluator · simulation = LLM runs ({meta.data!.sim_available ? "available" : "not run: " + meta.data!.sim_note}) · live = recorded platform calls. Never merged in one series.
              </NoticeStrip>
              <div className="vc-grid">
                <Card title="Gate logic (oracle)" action={<Link to="/matrix">Matrix</Link>}>
                  <div className="vc-stats">
                    <span className="vc-stat"><b>{pass}</b>/{rows.length} <small>rows pass</small></span>
                  </div>
                  <p className="vc-italic-help">Expected exits for scripted disclosures. Proves the rules are consistent, not that the agent follows them.</p>
                  <SegmentedChips label="Scope" options={["All", "Gate-critical"] as const} value={scope} onChange={setScope} />
                </Card>
                <Card title="Live calls" action={<Link to="/calls">Calls</Link>}>
                  <div className="vc-stats">
                    <span className="vc-stat"><b>{recorded.length}</b>/10 <small>recorded</small></span>
                    <span className="vc-vrule" />
                    <span className="vc-stat"><b>{liveOk}</b> <small>exit matched</small></span>
                  </div>
                  <p className="vc-italic-help">Plan: at least 8 calls, 4 in Hindi (2 female, 2 male voice).</p>
                </Card>
                <Card title="Open failure tickets" action={<Link to="/failures">Failures</Link>}>
                  <div className="vc-stats">
                    {sev.map(({ s, n }, i) => (
                      <span key={s} style={{ display: "contents" }}>
                        {i ? <span className="vc-vrule" /> : null}
                        <span className="vc-stat"><b>{n}</b> <small>{s}</small></span>
                      </span>
                    ))}
                  </div>
                  <p className="vc-italic-help">
                    Prompt rev {prompt.data!.rev} · {prompt.data!.tokens ?? "?"} tokens · {errors} lint error(s).
                  </p>
                </Card>
              </div>
              <ExitChart
                oracle={rows.map((r) => r.oracle!.expected)}
                live={recorded.map((c) => c.exit_actual).filter(Boolean)}
                on={on}
                toggle={(k) => setOn((o) => ({ ...o, [k]: !o[k] }))}
              />
            </>
          );
        }}
      </QueryGate>
    </Page>
  );
}

function ExitChart({ oracle, live, on, toggle }: { oracle: string[]; live: string[]; on: Record<string, boolean>; toggle: (k: string) => void }) {
  const data = useMemo(() => {
    const ids = [...EXIT_IDS, "CONTINUE"];
    return ids
      .map((id) => ({
        exit: id.replace(/^X-/, ""),
        oracle: oracle.filter((x) => exitBase(x) === id).length,
        live: live.filter((x) => exitBase(x) === id).length,
      }))
      .filter((d) => d.oracle || d.live);
  }, [oracle, live]);
  const totals = { oracle: oracle.length, live: live.length };
  return (
    <Card title="Exit distribution">
      <div className="vc-filters" style={{ marginBottom: "var(--vc-space-12)" }}>
        {SERIES.map((s) => (
          <LegendPill key={s.key} color={s.color} label={s.label} value={totals[s.key]} active={on[s.key]} onToggle={() => toggle(s.key)} />
        ))}
      </div>
      <div className="vc-chart" role="img" aria-label={`Exit distribution: ${data.map((d) => `${d.exit} oracle ${d.oracle} live ${d.live}`).join(", ")}`}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data}>
            <CartesianGrid stroke="var(--vc-divider)" vertical={false} />
            <XAxis dataKey="exit" stroke="var(--vc-divider)" tick={{ fill: "var(--vc-text-2)", fontSize: 11 }} interval={0} />
            <YAxis allowDecimals={false} stroke="var(--vc-divider)" tick={{ fill: "var(--vc-text-2)", fontSize: 11 }} />
            <RTooltip
              cursor={{ fill: "var(--vc-bg-hover)" }}
              contentStyle={{ background: "var(--vc-bg-raised)", border: "var(--vc-border-w) solid var(--vc-border)", borderRadius: "var(--vc-radius-4)", fontSize: "var(--vc-fs-sm)" }}
            />
            {SERIES.filter((s) => on[s.key]).map((s) => (
              <Bar key={s.key} dataKey={s.key} name={s.label} fill={s.color} radius={[2, 2, 0, 0]} />
            ))}
          </BarChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}
