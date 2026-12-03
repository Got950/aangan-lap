import { useState } from "react";
import { toast } from "sonner";
import { Page } from "../../app/Shell";
import { Button } from "../../components/ui/Button";
import { Card } from "../../components/ui/Card";
import { LegendPill, SegmentedChips } from "../../components/ui/Chips";
import { EmptyState, ErrorBanner, NoticeStrip, Skeleton } from "../../components/ui/Feedback";
import { Input, Select, Toggle } from "../../components/ui/Form";
import { CopyButton, Modal, Tooltip } from "../../components/ui/Overlay";
import { EvidencePill, ExitPill, StatusPill } from "../../components/ui/StatusPill";

/** /_kit: every primitive in default / hover / focus / disabled / loading / error / empty states (WS-U1). */
export function KitPage() {
  const [chip, setChip] = useState<"All" | "EN" | "HI">("All");
  const [on, setOn] = useState(true);
  const [modal, setModal] = useState(false);
  return (
    <Page title="UI kit">
      <Card title="Buttons">
        <div className="vc-row">
          <Button variant="primary">Primary</Button>
          <Button variant="primary" size="sm">Small</Button>
          <Button variant="outlined">Outlined</Button>
          <Button variant="secondary">Secondary</Button>
          <Button variant="ghost">Ghost</Button>
          <Button variant="destructive">Destructive</Button>
          <Button variant="primary" loading>Loading</Button>
          <Button variant="primary" disabled>Disabled</Button>
          <Tooltip content="Tooltip content"><Button variant="secondary">Hover me</Button></Tooltip>
          <CopyButton text="T-21" />
          <Button variant="secondary" onClick={() => setModal(true)}>Open modal</Button>
          <Button variant="secondary" onClick={() => toast.success("Saved")}>Toast</Button>
        </div>
      </Card>
      <div className="vc-grid">
        <Card title="Inputs">
          <div style={{ display: "grid", gap: "var(--vc-space-12)" }}>
            <Input label="Default" placeholder="Type…" help="Helper text is small italic" />
            <Input label="Error" defaultValue="abc" error="Must be a number" />
            <Input label="Disabled" disabled value="locked" readOnly />
            <Select label="Select" options={[{ value: "a", label: "Option A" }, { value: "b", label: "Option B" }]} />
          </div>
        </Card>
        <Card title="Toggle · chips · legend" action={<Toggle checked={on} onChange={setOn} label="Card toggle" />}>
          <div style={{ display: "grid", gap: "var(--vc-space-12)" }}>
            <SegmentedChips label="Lang" options={["All", "EN", "HI"] as const} value={chip} onChange={setChip} />
            <div className="vc-row">
              <LegendPill color="var(--vc-success)" label="Oracle" value={44} />
              <LegendPill color="var(--vc-brand-600)" label="Live" value={0} active={false} />
            </div>
            <Toggle checked={false} onChange={() => undefined} label="Disabled toggle" disabled />
          </div>
        </Card>
        <Card title="Status">
          <div className="vc-row">
            <StatusPill tone="success">pass</StatusPill>
            <StatusPill tone="warning" pulse>running</StatusPill>
            <StatusPill tone="error">fail</StatusPill>
            <StatusPill tone="neutral">planned</StatusPill>
            <ExitPill exit="X-HANDOFF" />
            <ExitPill exit="X-DQ{agri}" />
            <ExitPill exit="X-BOGUS" />
            <EvidencePill cls="live" />
            <EvidencePill cls="simulation" />
            <EvidencePill cls="oracle" />
          </div>
        </Card>
      </div>
      <NoticeStrip lead="Notice strip">secondary copy in muted text</NoticeStrip>
      <ErrorBanner error={new Error("calls.json: schema: 0.evidence_class Invalid input")} onRetry={() => undefined} />
      <div className="vc-grid">
        <Card title="Empty"><EmptyState title="No rows." hint="Hint text" action={<Button size="sm" variant="primary">Primary action</Button>} /></Card>
        <Card title="Loading"><Skeleton rows={3} /></Card>
        <Card title="Devanagari"><p lang="hi">नमस्ते, क्या मेरी बात सुनील जी से हो रही है? 75 लाख, 15 साल।</p></Card>
      </div>
      <Modal open={modal} onOpenChange={setModal} title="Modal title" actions={<><Button onClick={() => setModal(false)}>Cancel</Button><Button variant="primary" onClick={() => setModal(false)}>Confirm</Button></>}>
        <p className="vc-muted">Focus is trapped; Esc closes.</p>
      </Modal>
    </Page>
  );
}
