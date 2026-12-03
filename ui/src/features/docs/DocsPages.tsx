import { createColumnHelper } from "@tanstack/react-table";
import { useMemo, useState } from "react";
import { Page } from "../../app/Shell";
import { Card } from "../../components/ui/Card";
import { DataTable } from "../../components/ui/DataTable";
import { EmptyState, NoticeStrip, QueryGate } from "../../components/ui/Feedback";
import { Markdown } from "../../components/ui/Markdown";
import { CopyButton, Tabs } from "../../components/ui/Overlay";
import { EvidencePill, StatusPill } from "../../components/ui/StatusPill";
import { useDocs, useFt, usePrompt, useVariables } from "../../lib/api";
import type { Ft } from "../../lib/schemas";
import { useUi } from "../../lib/store";

/* ---------------- Failures ---------------- */
type FtRow = Ft[number];
const fcol = createColumnHelper<FtRow>();
const sevTone = (s?: string) => (s === "S1" ? "error" : s === "S2" ? "warning" : "neutral") as "error" | "warning" | "neutral";
const ftColumns = [
  fcol.accessor("FT", { header: "FT", cell: (i) => <span className="vc-mono">{i.getValue()}</span> }),
  fcol.accessor((r) => r.sev ?? "", { id: "sev", header: "Sev", cell: (i) => <StatusPill tone={sevTone(i.getValue())}>{i.getValue() || "?"}</StatusPill> }),
  fcol.accessor((r) => r.RC ?? "", { id: "rc", header: "Root cause", cell: (i) => <span className="vc-mono">{i.getValue()}</span> }),
  fcol.accessor((r) => r.observed ?? "", { id: "observed", header: "Observed" }),
  fcol.accessor((r) => r.expected ?? "", { id: "expected", header: "Expected" }),
  fcol.accessor((r) => r["patch (§P)"] ?? "", { id: "patch", header: "Patch" }),
  fcol.accessor((r) => r.status ?? "", { id: "status", header: "Status", cell: (i) => <StatusPill tone={i.getValue() === "closed" ? "success" : "warning"}>{i.getValue() || "open"}</StatusPill> }),
  fcol.accessor("evidence_class", { header: "Evidence", cell: (i) => <EvidencePill cls={i.getValue()} /> }),
];

export function FailuresPage() {
  const ft = useFt();
  return (
    <Page title="Failure tickets">
      <QueryGate queries={[ft]}>
        {() => (
          <>
            <NoticeStrip lead="Ledger">work/RETROSPECTIVE.md §2 · S1 = gate misfire / fabrication / gender violation · S2 = re-ask / wrong confirm / length · S3 = tone.</NoticeStrip>
            <DataTable label="Failure tickets" data={ft.data!} columns={ftColumns} empty="No failure tickets yet. They are filed from live calls (WS-10/11)." />
          </>
        )}
      </QueryGate>
    </Page>
  );
}

/* ---------------- Prompt ---------------- */
export function PromptPage() {
  const prompt = usePrompt();
  const collapsed = useUi((s) => s.collapsed);
  const toggle = useUi((s) => s.toggleCollapsed);
  return (
    <Page title="System prompt">
      <QueryGate queries={[prompt]}>
        {() => {
          const p = prompt.data!;
          const errs = p.lint.filter((l) => l.sev === "error");
          return (
            <>
              <NoticeStrip lead={`rev ${p.rev}`}>
                {p.tokens ?? "?"} tokens · bolna sha256 <span className="vc-mono">{p.sha256_bolna.slice(0, 16)}…</span> · {errs.length} lint error(s), {p.lint.filter((l) => l.sev === "warn").length} warning(s)
              </NoticeStrip>
              <Card title="Lint (work/scratch/lint_prompt.py)">
                {p.lint.length ? (
                  <ul style={{ margin: 0, paddingLeft: "var(--vc-space-20)" }}>
                    {p.lint.map((l, i) => (
                      <li key={i}>
                        <StatusPill tone={l.sev === "error" ? "error" : l.sev === "warn" ? "warning" : "neutral"}>{l.sev}</StatusPill>{" "}
                        <span className="vc-mono">{l.rule}</span> {l.msg}
                      </li>
                    ))}
                  </ul>
                ) : <EmptyState title="Clean" />}
              </Card>
              <nav aria-label="Prompt sections" className="vc-chips">
                {p.sections.map((s) => (
                  <a key={s.id} className="vc-chip" href={`#${s.id}`} style={{ display: "inline-flex", alignItems: "center" }}>{s.id}</a>
                ))}
              </nav>
              {p.sections.map((s) => (
                <Card
                  key={s.id}
                  id={s.id}
                  title={<span id={s.id}><span className="vc-mono">{s.id}</span> · {s.title}</span>}
                  action={
                    <span style={{ display: "inline-flex", gap: "var(--vc-space-4)" }}>
                      <CopyButton text={s.text} label={`Copy ${s.id}`} />
                      <button type="button" className="vc-btn vc-btn--ghost vc-btn--sm" aria-expanded={!collapsed[s.id]} onClick={() => toggle(s.id)}>
                        {collapsed[s.id] ? "Expand" : "Collapse"}
                      </button>
                    </span>
                  }
                >
                  {collapsed[s.id] ? null : <pre className="vc-pre vc-deva">{highlightVars(s.text)}</pre>}
                </Card>
              ))}
            </>
          );
        }}
      </QueryGate>
    </Page>
  );
}

export function highlightVars(text: string) {
  const parts = text.split(/(\{\{\s*[a-z_]+\s*\}\})/g);
  return parts.map((p, i) => (i % 2 ? <span key={i} className="vc-var">{p}</span> : p));
}

/* ---------------- Variables ---------------- */
export function VariablesPage() {
  const v = useVariables();
  return (
    <Page title="Variables">
      <QueryGate queries={[v]}>
        {() => (
          <>
            <NoticeStrip lead="Contract">PLAN §6.1 · prompt P01 fallbacks · work/VARIABLES.md</NoticeStrip>
            <Card title="Binding matrix"><RecordTable rows={v.data!.binding} label="Binding matrix" /></Card>
            <Card title="Normalizer truth table"><RecordTable rows={v.data!.normalizer} label="Normalizer" /></Card>
          </>
        )}
      </QueryGate>
    </Page>
  );
}

function RecordTable({ rows, label }: { rows: Record<string, string>[]; label: string }) {
  const cols = useMemo(() => Object.keys(rows[0] ?? {}).map((k) => ({ accessorKey: k, header: k, cell: (i: { getValue: () => unknown }) => <span className="vc-deva">{String(i.getValue()).replace(/`/g, "")}</span> })), [rows]);
  return <DataTable label={label} data={rows} columns={cols} paginate={false} />;
}

/* ---------------- Retro / Plan ---------------- */
export function RetroPage() {
  const docs = useDocs();
  return (
    <Page title="Retrospective">
      <QueryGate queries={[docs]}>
        {() => <Card title={docs.data!.retro.path}><Markdown source={docs.data!.retro.markdown} /></Card>}
      </QueryGate>
    </Page>
  );
}

export function PlanPage() {
  const docs = useDocs();
  const [tab, setTab] = useState("plan");
  return (
    <Page title="Docs">
      <QueryGate queries={[docs]}>
        {() => (
          <Card>
            <Tabs
              label="Documents"
              value={tab}
              onChange={setTab}
              tabs={[
                { value: "plan", label: "PLAN.md", content: <Markdown source={docs.data!.plan.markdown} /> },
                { value: "status", label: "STATUS.md", content: <Markdown source={docs.data!.status.markdown} /> },
              ]}
            />
          </Card>
        )}
      </QueryGate>
    </Page>
  );
}
