import { parseAsString, useQueryState } from "nuqs";
import { Send, Trash2 } from "lucide-react";
import { useState, type ReactNode } from "react";
import { Link } from "react-router";
import { toast } from "sonner";
import { Page } from "../../app/Shell";
import { Button } from "../../components/ui/Button";
import { Card } from "../../components/ui/Card";
import { NoticeStrip, QueryGate } from "../../components/ui/Feedback";
import { Select } from "../../components/ui/Form";
import { CopyButton, Tabs } from "../../components/ui/Overlay";
import { ExitPill, StatusPill } from "../../components/ui/StatusPill";
import { useAnchors, useVariables } from "../../lib/api";
import { detectExits } from "../../lib/exits";
import { chatComplete, type ChatMsg } from "../../lib/liveAdapter";
import type { Anchors } from "../../lib/schemas";
import { useLive } from "../../lib/store";
import { highlightVars } from "../docs/DocsPages";

/* Value tokens the agent reflects back (ledger-by-echo, PLAN D-09). Highlight only; no gate logic. */
const ECHO_RX = new RegExp(
  [
    "\\d+(?:\\.\\d+)?\\s*(?:lakh|crore|years?|months?|लाख|करोड़|साल|महीने)",
    "residential|commercial|industrial|agricultural|flat|house|shop|office|factory|plot",
    "sole|jointly|joint|your name alone|originals?|photocop(?:y|ies)|salaried|self[- ]employed|business|job|bank|cash",
    "घर|फ़्लैट|दुकान|ऑफ़िस|फ़ैक्ट्री|जॉइंट|ओरिजिनल|नौकरी|बिज़नेस|बैंक|कैश",
  ].join("|"),
  "gi",
);

export function highlightEcho(text: string): ReactNode[] {
  const out: ReactNode[] = [];
  let last = 0;
  for (const m of text.matchAll(ECHO_RX)) {
    const i = m.index ?? 0;
    if (i > last) out.push(text.slice(last, i));
    out.push(<mark key={i} className="vc-echo">{m[0]}</mark>);
    last = i + m[0].length;
  }
  if (last < text.length) out.push(text.slice(last));
  return out;
}

interface Turn { role: "user" | "assistant"; content: string }

/** Parse "Agent: …" / "Customer: …" lines (also "assistant:"/"user:"). */
export function parseTranscript(src: string): Turn[] {
  const turns: Turn[] = [];
  for (const raw of src.split(/\r?\n/)) {
    const m = raw.match(/^\s*(agent|assistant|bot|customer|user|caller)\s*[:：-]\s*(.*)$/i);
    if (m) turns.push({ role: /agent|assistant|bot/i.test(m[1]!) ? "assistant" : "user", content: m[2]!.trim() });
    else if (raw.trim() && turns.length) turns[turns.length - 1]!.content += " " + raw.trim();
  }
  return turns;
}

function TurnList({ turns, anchors }: { turns: Turn[]; anchors: Anchors }) {
  const firstExit = turns.findIndex((t) => t.role === "assistant" && detectExits(t.content, anchors).length);
  return (
    <div className="vc-chat-log" aria-live="polite">
      {turns.map((t, i) => {
        const exits = t.role === "assistant" ? detectExits(t.content, anchors) : [];
        const afterExit = firstExit >= 0 && i > firstExit && t.role === "assistant" && /\?/.test(t.content);
        return (
          <div key={i} className="vc-msg" data-role={t.role} lang={/[ऀ-ॿ]/.test(t.content) ? "hi" : undefined}>
            <div className="vc-meta">
              {t.role === "assistant" ? "Agent" : "Customer"} · {t.content.split(/\s+/).filter(Boolean).length}w
              {exits.map((x) => <ExitPill key={x} exit={x} />)}
              {afterExit ? <StatusPill tone="error">question after exit</StatusPill> : null}
            </div>
            {t.role === "assistant" ? highlightEcho(t.content) : t.content}
          </div>
        );
      })}
    </div>
  );
}

export function ConsolePage() {
  const vars = useVariables();
  const anchors = useAnchors();
  const [preset, setPreset] = useQueryState("preset", parseAsString.withDefault("HI-F"));
  const live = useLive();
  const [chat, setChat] = useState<Turn[]>([]);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState(false);
  const [replay, setReplay] = useState("");

  return (
    <Page title="Console" actions={<Link to="/settings">LLM settings</Link>}>
      <QueryGate queries={[vars, anchors]}>
        {() => {
          const v = vars.data!;
          const names = Object.keys(v.presets);
          const cur = v.presets[preset] ?? v.presets[names[0]!]!;
          const send = async () => {
            const text = draft.trim();
            if (!text || busy) return;
            const next: Turn[] = [...chat, { role: "user", content: text }];
            setChat(next);
            setDraft("");
            setBusy(true);
            try {
              const msgs: ChatMsg[] = [{ role: "system", content: cur.rendered }, ...next];
              const reply = await chatComplete(live, msgs);
              setChat([...next, { role: "assistant", content: reply }]);
            } catch (e) {
              toast.error(e instanceof Error ? e.message : String(e));
            } finally {
              setBusy(false);
            }
          };
          return (
            <>
              <NoticeStrip lead="Read-only render">Presets come from work/scratch/bindings/*.json, rendered by render_prompt.py (D-14: no prompt rendering in the browser). Chat results are informal and never count as simulation or live evidence.</NoticeStrip>
              <div className="vc-console">
                <Card title="Variable binding" action={<span className="vc-mono vc-muted">{Object.keys(cur.values).length}/9 call vars</span>}>
                  <div className="vc-row" style={{ marginBottom: "var(--vc-space-12)" }}>
                    <Select label="Preset" value={preset} onChange={(e) => setPreset(e.target.value)} options={names.map((n) => ({ value: n, label: n }))} />
                  </div>
                  <dl className="vc-kv">
                    {v.vars.map((k) => (
                      <span key={k} style={{ display: "contents" }}>
                        <dt>{k}</dt>
                        <dd lang={/[ऀ-ॿ]/.test(cur.values[k] ?? "") ? "hi" : undefined}>
                          {k in cur.values ? (cur.values[k] === "" ? <span className="vc-faint">(empty → fallback)</span> : cur.values[k]) : <span className="vc-faint">message log (not a call var)</span>}
                        </dd>
                      </span>
                    ))}
                  </dl>
                </Card>
                <Card title="Rendered prompt">
                  <Tabs
                    label="Render target"
                    tabs={[
                      { value: "sim", label: `sim · ${preset}`, content: <RenderedPre text={cur.rendered} /> },
                      { value: "bolna", label: "bolna", content: <RenderedPre text={v.targets.bolna} single /> },
                      { value: "retell", label: "retell", content: <RenderedPre text={v.targets.retell} /> },
                    ]}
                  />
                </Card>
                <Card title="Chat (optional LLM)" action={<Button size="sm" variant="ghost" onClick={() => setChat([])} aria-label="Clear chat"><Trash2 aria-hidden /></Button>}>
                  <div className="vc-chat">
                    {chat.length ? <TurnList turns={chat} anchors={anchors.data!} /> : (
                      <div className="vc-chat-log vc-italic-help">
                        {live.apiKey ? "Type as the customer. The agent speaks first only if you send an empty-ish opener like hello." : "Set an API key in Settings to chat with the rendered prompt. Key stays in memory only."}
                      </div>
                    )}
                    <form className="vc-chat-input" onSubmit={(e) => { e.preventDefault(); void send(); }}>
                      <input className="vc-input" aria-label="Customer utterance" placeholder="haan ji bol raha hoon…" value={draft} onChange={(e) => setDraft(e.target.value)} disabled={!live.apiKey} />
                      <Button type="submit" variant="primary" loading={busy} disabled={!live.apiKey || !draft.trim()} aria-label="Send">
                        <Send aria-hidden />
                      </Button>
                    </form>
                  </div>
                </Card>
                <Card title="Transcript replay">
                  <div className="vc-chat">
                    <textarea
                      className="vc-textarea vc-deva"
                      rows={6}
                      aria-label="Paste transcript"
                      placeholder={"Agent: नमस्ते…\nCustomer: haan ji\n…"}
                      value={replay}
                      onChange={(e) => setReplay(e.target.value)}
                    />
                    <TurnList turns={parseTranscript(replay)} anchors={anchors.data!} />
                  </div>
                </Card>
              </div>
            </>
          );
        }}
      </QueryGate>
    </Page>
  );
}

function RenderedPre({ text, single }: { text: string; single?: boolean }) {
  return (
    <div>
      <div style={{ display: "flex", justifyContent: "flex-end" }}><CopyButton text={text} label="Copy rendered prompt" /></div>
      <pre className="vc-pre vc-deva">{single ? text : highlightVars(text)}</pre>
    </div>
  );
}
