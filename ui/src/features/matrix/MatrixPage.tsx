import { createColumnHelper } from "@tanstack/react-table";
import { parseAsBoolean, parseAsString, parseAsStringLiteral, useQueryState } from "nuqs";
import { Page } from "../../app/Shell";
import { SegmentedChips } from "../../components/ui/Chips";
import { DataTable } from "../../components/ui/DataTable";
import { NoticeStrip, QueryGate } from "../../components/ui/Feedback";
import { Toggle } from "../../components/ui/Form";
import { EvidencePill, ExpectedExit, StatusPill } from "../../components/ui/StatusPill";
import { useCalls, useMatrix } from "../../lib/api";
import type { MatrixRow } from "../../lib/schemas";

const EVIDENCE = ["All", "oracle", "live", "none"] as const;
const col = createColumnHelper<MatrixRow & { live: string[] }>();

const columns = [
  col.accessor("id", { header: "ID", cell: (i) => <span className="vc-mono">{i.getValue()}</span>, sortingFn: (a, b) => idKey(a.original.id) - idKey(b.original.id) }),
  col.accessor("cat", { header: "Cat" }),
  col.accessor("lang", { header: "Lang" }),
  col.accessor("behavior", { header: "Customer behaviour", cell: (i) => <span lang={/[ऀ-ॿ]/.test(i.getValue()) ? "hi" : undefined}>{i.getValue()}</span> }),
  col.accessor("exit", { header: "Expected exit", cell: (i) => <ExpectedExit text={i.getValue()} /> }),
  col.accessor((r) => r.oracle?.actual ?? "", { id: "oracle", header: "Oracle", cell: (i) => {
    const o = i.row.original.oracle;
    if (!o) return <span className="vc-faint">not scripted</span>;
    return <StatusPill tone={o.pass ? "success" : "error"}>{o.pass ? `pass · ${o.actual}` : `FAIL · ${o.actual}`}</StatusPill>;
  } }),
  col.accessor((r) => r.live.join(", "), { id: "live", header: "Live", cell: (i) => i.getValue() || <span className="vc-faint">—</span> }),
  col.accessor("gate_critical", { header: "Gate", cell: (i) => (i.getValue() ? <StatusPill tone="warning">critical</StatusPill> : null) }),
  col.display({ id: "ev", header: "Evidence", cell: (i) => (i.row.original.oracle ? <EvidencePill cls="oracle" /> : null) }),
];

const idKey = (id: string) => {
  const m = id.match(/(\d+)([a-z]?)/);
  return m ? Number(m[1]) * 100 + (m[2] ? m[2].charCodeAt(0) - 96 : 0) : 0;
};

export function MatrixPage() {
  const matrix = useMatrix();
  const calls = useCalls();
  const [q, setQ] = useQueryState("q", parseAsString.withDefault(""));
  const [ev, setEv] = useQueryState("ev", parseAsStringLiteral(EVIDENCE).withDefault("All"));
  const [gate, setGate] = useQueryState("gate", parseAsBoolean.withDefault(false));
  return (
    <Page title="Test matrix">
      <QueryGate queries={[matrix, calls]}>
        {() => {
          const liveBy = new Map<string, string[]>();
          for (const c of calls.data!) for (const t of c.scenario.match(/T-\d+[a-z]?/g) ?? []) liveBy.set(t, [...(liveBy.get(t) ?? []), c.lc_id]);
          const needle = q.trim().toLowerCase();
          const rows = matrix.data!
            .map((r) => ({ ...r, live: liveBy.get(r.id) ?? [] }))
            .filter((r) => !gate || r.gate_critical)
            .filter((r) => ev === "All" || (ev === "oracle" ? !!r.oracle : ev === "live" ? r.live.length > 0 : !r.oracle && r.live.length === 0))
            .filter((r) => !needle || `${r.id} ${r.cat} ${r.behavior} ${r.exit} ${r.assertion}`.toLowerCase().includes(needle));
          const scripted = matrix.data!.filter((r) => r.oracle);
          return (
            <>
              <NoticeStrip lead="Source">PLAN §12.2 rows; oracle column = work/scratch/oracle.py over scenarios.yaml ({scripted.filter((r) => r.oracle!.pass).length}/{scripted.length} pass). Live column = calls that list the row in work/LINKS.md.</NoticeStrip>
              <div className="vc-filters">
                <input className="vc-input" data-page-search placeholder="Filter rows  ( / )" aria-label="Filter rows" value={q} onChange={(e) => setQ(e.target.value || null)} />
                <SegmentedChips label="Evidence" options={EVIDENCE} value={ev} onChange={(v) => setEv(v === "All" ? null : v)} />
                <label className="vc-muted" style={{ display: "inline-flex", gap: "var(--vc-space-8)", alignItems: "center" }}>
                  <Toggle checked={gate} onChange={(v) => setGate(v || null)} label="Gate-critical only" /> Gate-critical only
                </label>
                <span className="vc-muted" aria-live="polite">{rows.length} rows</span>
              </div>
              <DataTable label="Test matrix" data={rows} columns={columns} empty="No rows match these filters." initialSort={[{ id: "id", desc: false }]} />
            </>
          );
        }}
      </QueryGate>
    </Page>
  );
}
