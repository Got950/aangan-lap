import {
  Menu, MessageSquare, Moon, Sun,
} from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { NavLink, Outlet, useLocation } from "react-router";
import { Button } from "../components/ui/Button";
import { Tooltip } from "../components/ui/Overlay";
import { useCalls, useMeta } from "../lib/api";
import { useUi } from "../lib/store";
import { CommandPalette, useHotkeys } from "./CommandPalette";
import { NAV, NAV_REF } from "./nav";

function CallsCounter() {
  const calls = useCalls();
  const n = calls.data?.filter((c) => c.status === "recorded").length;
  return (
    <span className="vc-counter">
      Calls: <b>{n ?? "–"}/10</b>
    </span>
  );
}

export function Shell() {
  const theme = useUi((s) => s.theme);
  const toggleTheme = useUi((s) => s.toggleTheme);
  const [open, setOpen] = useState(false);
  const [palette, setPalette] = useState(false);
  const loc = useLocation();
  const meta = useMeta();
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);
  useEffect(() => setOpen(false), [loc.pathname]);
  useHotkeys(() => setPalette(true), () => {
    setOpen(false);
    setPalette(false);
  });

  return (
    <div className="vc-shell">
      <a href="#main" className="vc-skip">
        Skip to content
      </a>
      <header className="vc-topbar">
        <Button variant="ghost" icon className="vc-hamburger" aria-label="Open navigation" aria-expanded={open} onClick={() => setOpen((v) => !v)}>
          <Menu aria-hidden />
        </Button>
        <span className="vc-wordmark">Aangan Capital</span>
        <nav aria-label="Top">
          <NavLink to="/plan">Docs</NavLink>
          <NavLink to="/calls">Evidence</NavLink>
          <NavLink to="/retro">Retro</NavLink>
        </nav>
        <div className="vc-right">
          <CallsCounter />
          <Tooltip content={<span>Command palette <kbd className="vc-kbd">Ctrl K</kbd></span>}>
            <Button variant="ghost" size="sm" onClick={() => setPalette(true)} aria-label="Open command palette">
              <kbd className="vc-kbd">⌘K</kbd>
            </Button>
          </Tooltip>
          <Tooltip content={theme === "dark" ? "Light theme" : "Dark theme"}>
            <Button variant="ghost" icon aria-label="Toggle theme" onClick={toggleTheme}>
              {theme === "dark" ? <Sun aria-hidden /> : <Moon aria-hidden />}
            </Button>
          </Tooltip>
        </div>
      </header>
      <div className="vc-body">
        <div className="vc-scrim" data-open={open} onClick={() => setOpen(false)} aria-hidden />
        <aside className="vc-sidebar" data-open={open} aria-label="Sidebar">
          <div className="vc-project">
            <span className="vc-avatar" aria-hidden>
              A
            </span>
            <span style={{ minWidth: 0 }}>
              <div className="vc-name">assign</div>
              <div className="vc-role vc-mono">prompt rev {meta.data?.prompt_rev ?? "…"}</div>
            </span>
          </div>
          <nav className="vc-nav" aria-label="Primary">
            {NAV.map((n) => (
              <NavLink key={n.to} to={n.to} end={"end" in n ? n.end : false}>
                <n.icon aria-hidden />
                {n.label}
              </NavLink>
            ))}
            <div className="vc-nav-label">Reference</div>
            {NAV_REF.map((n) => (
              <NavLink key={n.to} to={n.to}>
                <n.icon aria-hidden />
                {n.label}
              </NavLink>
            ))}
          </nav>
          <div className="vc-pinned vc-nav-label">
            <span className="vc-mono">evidence: oracle ≠ simulation ≠ live</span>
          </div>
        </aside>
        <Outlet />
      </div>
      <Tooltip content="Open the Console chat">
        <NavLink to="/console" className="vc-launcher" aria-label="Open Console chat">
          <MessageSquare aria-hidden />
        </NavLink>
      </Tooltip>
      <CommandPalette open={palette} onOpenChange={setPalette} />
    </div>
  );
}

export function Page({ title, actions, children }: { title: string; actions?: ReactNode; children: ReactNode }) {
  useEffect(() => {
    document.title = `${title} · Aangan LAP console`;
  }, [title]);
  return (
    <div className="vc-main">
      <div className="vc-pageheader">
        <h1 style={{ margin: 0, fontSize: "var(--vc-fs-md)", fontWeight: "var(--vc-fw-medium)" }}>{title}</h1>
        {actions ? <div className="vc-actions">{actions}</div> : null}
      </div>
      <main id="main" className="vc-content" tabIndex={-1}>
        <div className="vc-column">{children}</div>
      </main>
    </div>
  );
}
