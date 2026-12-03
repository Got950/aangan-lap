import { createColumnHelper } from "@tanstack/react-table";
import { parseAsStringLiteral, useQueryState } from "nuqs";
import { ExternalLink } from "lucide-react";
import JsonView from "react18-json-view";
import { Link, useNavigate, useParams } from "react-router";
import { Page } from "../../app/Shell";
import { Card } from "../../components/ui/Card";
import { SegmentedChips } from "../../components/ui/Chips";
import { DataTable } from "../../components/ui/DataTable";
import { EmptyState, NoticeStrip, QueryGate } from "../../components/ui/Feedback";
import { CopyButton } from "../../components/ui/Overlay";
import { EvidencePill, ExitPill, ExpectedExit, StatusPill } from "../../components/ui/StatusPill";
import { useCalls, useMatrix } from "../../lib/api";
import type { Call } from "../../lib/schemas";
import { exitBase } from "../../lib/exits";

const LANGS = ["All", "EN", "HI"] as const;
const col = createColumnHelper<Call>();

const verdict = (c: Call) =>
  c.status === "planned" ? <StatusPill tone="neutral">planned</StatusPill>
    : !c.exit_actual ? <StatusPill tone="warning">no exit</StatusPill>
      : exitBase(c.exit_actual) === exitBase(c.exit_expected) ? <StatusPill tone="success">match</StatusPill>
        : <StatusPill tone="error">mismatch</StatusPill>;

const columns = [
  col.accessor("lc_id", { header: "Call", cell: (i) => <span className="vc-mono">{i.getValue()}</span> }),
  col.accessor("deploy", { header: "Deployment", cell: (i) => <span className="vc-mono">{i.getValue()}</span> }),
  col.accessor("lang", { header: "Lang" }),
  col.accessor("scenario", { header: "Rows" }),
  col.accessor("exit_expected", { header: "Expected", cell: (i) => <ExitPill exit={i.getValue()} /> }),
  col.accessor("exit_actual", { header: "Actual", cell: (i) => <ExitPill exit={i.getValue()} /> }),
  col.display({ id: "verdict", header: "Verdict", cell: (i) => verdict(i.row.original) }),
  col.accessor("date", { header: "Date", cell: (i) => <span className="vc-num">{i.getValue() || "—"}</span> }),
  col.accessor((c) => c.ft_ids.join(", "), { id: "ft", header: "FT" }),
  col.display({ id: "ev", header: "Evidence", cell: () => <EvidencePill cls="live" /> }),
];

export function CallsPage() {
  const calls = useCalls();
  const nav = useNavigate();
  const [lang, setLang] = useQueryState("lang", parseAsStringLiteral(LANGS).withDefault("All"));
  return (
    <Page title="Calls">
      <QueryGate queries={[calls]}>
        {() => {
          const rows = calls.data!.filter((c) => lang === "All" || c.lang.includes(lang));
          return (
            <>
              <NoticeStrip lead="Live evidence">Rows come from work/LINKS.md. A call counts only once its recording link is filled in; planned rows are the WS-10/11 script (work/TEST_MATRIX.md).</NoticeStrip>
              <div className="vc-filters">
                <SegmentedChips label="Language" options={LANGS} value={lang} onChange={(v) => setLang(v === "All" ? null : v)} />
                <span className="vc-muted" aria-live="polite">{rows.length} calls</span>
              </div>
              <DataTable label="Live calls" data={rows} columns={columns} onRowClick={(c) => nav(`/calls/${c.lc_id}`)} empty="No calls for this filter." />
            </>
          );
        }}
      </QueryGate>
    </Page>
  );
}

export function CallDetailPage() {
  const { id } = useParams();
  const calls = useCalls();
  const matrix = useMatrix();
  return (
    <Page title={`Call ${id}`} actions={<Link to="/calls">All calls</Link>}>
      <QueryGate queries={[calls, matrix]}>
        {() => {
          const c = calls.data!.find((x) => x.lc_id === id);
          if (!c) return <EmptyState title={`No call ${id}`} action={<Link to="/calls">Back to calls</Link>} />;
          const rowIds: string[] = c.scenario.match(/T-\d+[a-z]?/g) ?? [];
          const rows = matrix.data!.filter((r) => rowIds.includes(r.id));
          return (
            <>
              <div className="vc-grid">
                <Card title="Outcome">
                  <dl className="vc-kv">
                    <dt>expected</dt><dd><ExitPill exit={c.exit_expected} /></dd>
                    <dt>actual</dt><dd><ExitPill exit={c.exit_actual} /></dd>
                    <dt>verdict</dt><dd>{verdict(c)}</dd>
                    <dt>deploy</dt><dd className="vc-mono">{c.deploy}</dd>
                    <dt>lang</dt><dd>{c.lang}</dd>
                    <dt>date</dt><dd>{c.date || "—"}</dd>
                  </dl>
                </Card>
                <Card title="Prompt pin (G-pin)">
                  <dl className="vc-kv">
                    <dt>rev</dt><dd className="vc-mono">{c.prompt_rev || "—"}</dd>
                    <dt>sha256</dt>
                    <dd className="vc-mono">
                      {c.prompt_sha256 ? <>{c.prompt_sha256.slice(0, 16)}… <CopyButton text={c.prompt_sha256} label="Copy sha256" /></> : "—"}
                    </dd>
                  </dl>
                </Card>
                <Card title="Review checks">
                  <dl className="vc-kv">
                    {Object.entries(c.checks).map(([k, v]) => (
                      <span key={k} style={{ display: "contents" }}><dt>{k}</dt><dd>{v || "—"}</dd></span>
                    ))}
                    <dt>FT</dt><dd>{c.ft_ids.join(", ") || "—"}</dd>
                  </dl>
                </Card>
              </div>
              <Card title="Recording">
                {c.recording_url ? (
                  <>
                    <audio controls preload="none" src={c.recording_url} style={{ width: "100%" }}>
                      <a href={c.recording_url}>Download recording</a>
                    </audio>
                    <p><a href={c.recording_url} target="_blank" rel="noopener noreferrer">Open recording <ExternalLink width="1em" height="1em" aria-hidden /></a></p>
                  </>
                ) : (
                  <EmptyState title="Not recorded yet" hint="Fill the recording column for this row in work/LINKS.md, then run pnpm data." />
                )}
              </Card>
              <Card title="Transcript">
                {c.transcript_url ? (
                  <a href={c.transcript_url} target="_blank" rel="noopener noreferrer">Open transcript <ExternalLink width="1em" height="1em" aria-hidden /></a>
                ) : (
                  <EmptyState title="No transcript link" />
                )}
              </Card>
              <Card title="Outcome record (calls.json)">
                <div className="vc-mono"><JsonView src={c} collapsed={1} enableClipboard={false} /></div>
              </Card>
              <Card title="Test rows covered">
                {rows.length ? (
                  <dl className="vc-kv">
                    {rows.map((r) => (
                      <span key={r.id} style={{ display: "contents" }}>
                        <dt>{r.id}</dt>
                        <dd lang={r.lang.startsWith("HI") ? "hi" : undefined}>{r.behavior} → <ExpectedExit text={r.exit} /></dd>
                      </span>
                    ))}
                  </dl>
                ) : <EmptyState title="No matrix rows linked" />}
              </Card>
            </>
          );
        }}
      </QueryGate>
    </Page>
  );
}
