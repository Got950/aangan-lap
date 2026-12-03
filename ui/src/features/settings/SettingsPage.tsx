import { useState } from "react";
import { toast } from "sonner";
import { Page } from "../../app/Shell";
import { Button } from "../../components/ui/Button";
import { Card } from "../../components/ui/Card";
import { SegmentedChips } from "../../components/ui/Chips";
import { NoticeStrip } from "../../components/ui/Feedback";
import { Input, Select } from "../../components/ui/Form";
import { Modal } from "../../components/ui/Overlay";
import { useLive, useUi } from "../../lib/store";

export function SettingsPage() {
  const theme = useUi((s) => s.theme);
  const setTheme = useUi((s) => s.setTheme);
  const pageSize = useUi((s) => s.pageSize);
  const setPageSize = useUi((s) => s.setPageSize);
  const live = useLive();
  const [urlErr, setUrlErr] = useState<string>();
  const [confirm, setConfirm] = useState(false);

  return (
    <Page title="Settings">
      <div className="vc-grid">
        <Card title="Appearance">
          <SegmentedChips label="Theme" options={["dark", "light"] as const} value={theme} onChange={setTheme} />
          <div style={{ marginTop: "var(--vc-space-12)" }}>
            <Select label="Table rows per page" value={String(pageSize)} onChange={(e) => setPageSize(Number(e.target.value))} options={[10, 25, 50, 100].map((n) => ({ value: String(n), label: String(n) }))} />
          </div>
        </Card>
        <Card title="Data source">
          <p className="vc-italic-help">Snapshot JSON in ui/public/data, emitted by work/scratch/export_ui_data.py. Regenerate with pnpm data after editing LINKS.md or RETROSPECTIVE.md.</p>
          <SegmentedChips label="Data source" options={["snapshot"] as const} value="snapshot" onChange={() => undefined} />
        </Card>
        <Card title="LLM for Console chat" action={<Button size="sm" variant="secondary" disabled={!live.apiKey} onClick={() => setConfirm(true)}>Forget key</Button>}>
          <NoticeStrip lead="Memory only">The key is never written to storage or the repo; a reload clears it.</NoticeStrip>
          <div style={{ display: "grid", gap: "var(--vc-space-12)", marginTop: "var(--vc-space-12)" }}>
            <Input label="API key" type="password" autoComplete="off" value={live.apiKey} onChange={(e) => live.set({ apiKey: e.target.value })} />
            <Input
              label="Base URL (OpenAI-compatible)"
              value={live.baseUrl}
              error={urlErr}
              onChange={(e) => {
                const v = e.target.value;
                live.set({ baseUrl: v });
                setUrlErr(/^https:\/\/\S+$/.test(v) ? undefined : "Must be an https URL");
              }}
            />
            <Input label="Model" value={live.model} onChange={(e) => live.set({ model: e.target.value })} help="PLAN D-05: gpt-4.1, temperature 0.2, max_tokens 240" />
          </div>
        </Card>
      </div>
      <Modal
        open={confirm}
        onOpenChange={setConfirm}
        title="Forget the API key?"
        actions={
          <>
            <Button variant="secondary" onClick={() => setConfirm(false)}>Cancel</Button>
            <Button variant="destructive" onClick={() => { live.set({ apiKey: "" }); setConfirm(false); toast.success("Key cleared"); }}>Forget key</Button>
          </>
        }
      >
        <p className="vc-muted">The Console chat will be disabled until a key is entered again.</p>
      </Modal>
    </Page>
  );
}
