import * as Dialog from "@radix-ui/react-dialog";
import { Command } from "cmdk";
import { useEffect, useRef } from "react";
import { useNavigate } from "react-router";
import { useCalls, useMatrix } from "../lib/api";
import { useUi } from "../lib/store";
import { NAV, NAV_REF } from "./nav";

/** Global keys: Ctrl/⌘+K palette, "/" focus page search, "g c" Calls, "g m" Matrix, Esc closes layers (kit §6). */
export function useHotkeys(openPalette: () => void, closeAll: () => void) {
  const nav = useNavigate();
  const pending = useRef<string | null>(null);
  useEffect(() => {
    const typing = (el: EventTarget | null) =>
      el instanceof HTMLElement && (el.isContentEditable || ["INPUT", "TEXTAREA", "SELECT"].includes(el.tagName));
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        openPalette();
        return;
      }
      if (e.key === "Escape") return closeAll();
      if (typing(e.target) || e.metaKey || e.ctrlKey || e.altKey) return;
      if (e.key === "/") {
        const search = document.querySelector<HTMLInputElement>("[data-page-search]");
        if (search) {
          e.preventDefault();
          search.focus();
        }
        return;
      }
      if (pending.current === "g") {
        pending.current = null;
        const to = { c: "/calls", m: "/matrix", p: "/prompt", o: "/", f: "/failures" }[e.key];
        if (to) nav(to);
        return;
      }
      if (e.key === "g") {
        pending.current = "g";
        setTimeout(() => (pending.current = null), 1000);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [nav, openPalette, closeAll]);
}

export function CommandPalette({ open, onOpenChange }: { open: boolean; onOpenChange: (v: boolean) => void }) {
  const nav = useNavigate();
  const calls = useCalls();
  const matrix = useMatrix();
  const toggleTheme = useUi((s) => s.toggleTheme);
  const go = (to: string) => {
    onOpenChange(false);
    nav(to);
  };
  return (
    <Dialog.Root open={open} onOpenChange={onOpenChange}>
      <Dialog.Portal>
        <Dialog.Overlay className="vc-overlay" />
        <Dialog.Content className="vc-palette" aria-describedby={undefined}>
          <Dialog.Title className="vc-sr-only">Command palette</Dialog.Title>
          <Command label="Command palette">
            <Command.Input placeholder="Jump to a page, call (LC-01) or test row (T-21)…" autoFocus />
            <Command.List>
              <Command.Empty>No match.</Command.Empty>
              <Command.Group heading="Pages">
                {[...NAV, ...NAV_REF].map((n) => (
                  <Command.Item key={n.to} value={`page ${n.label}`} onSelect={() => go(n.to)}>
                    <n.icon width="1em" height="1em" aria-hidden /> {n.label}
                  </Command.Item>
                ))}
                <Command.Item value="action toggle theme" onSelect={() => { toggleTheme(); onOpenChange(false); }}>
                  Toggle theme
                </Command.Item>
              </Command.Group>
              <Command.Group heading="Calls">
                {(calls.data ?? []).map((c) => (
                  <Command.Item key={c.lc_id} value={`${c.lc_id} ${c.scenario} ${c.lang}`} onSelect={() => go(`/calls/${c.lc_id}`)}>
                    <span className="vc-mono">{c.lc_id}</span> {c.scenario} · {c.lang}
                  </Command.Item>
                ))}
              </Command.Group>
              <Command.Group heading="Test rows">
                {(matrix.data ?? []).map((r) => (
                  <Command.Item key={r.id} value={`${r.id} ${r.behavior}`} onSelect={() => go(`/matrix?q=${encodeURIComponent(r.id)}`)}>
                    <span className="vc-mono">{r.id}</span> {r.behavior.slice(0, 60)}
                  </Command.Item>
                ))}
              </Command.Group>
            </Command.List>
          </Command>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
