import type { UseQueryResult } from "@tanstack/react-query";
import { AlertTriangle, Inbox } from "lucide-react";
import type { ReactNode } from "react";
import { Button } from "./Button";

export function NoticeStrip({ lead, children }: { lead?: string; children: ReactNode }) {
  return (
    <div className="vc-notice" role="note">
      {lead ? <b>{lead} · </b> : null}
      {children}
    </div>
  );
}

export function ErrorBanner({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const msg = error instanceof Error ? error.message : String(error);
  return (
    <div className="vc-notice vc-notice--error" role="alert">
      <AlertTriangle aria-hidden width="1em" height="1em" />
      <span>
        <b>Data unavailable</b> · {msg}
      </span>
      {onRetry ? (
        <Button size="sm" variant="secondary" onClick={onRetry} style={{ marginLeft: "auto" }}>
          Retry
        </Button>
      ) : null}
    </div>
  );
}

export function EmptyState({ title, hint, action }: { title: string; hint?: ReactNode; action?: ReactNode }) {
  return (
    <div className="vc-empty">
      <Inbox aria-hidden />
      <div>{title}</div>
      {hint ? <div className="vc-italic-help">{hint}</div> : null}
      {action}
    </div>
  );
}

export function Skeleton({ rows = 3 }: { rows?: number }) {
  return (
    <div aria-busy="true" aria-label="Loading" style={{ display: "grid", gap: "var(--vc-space-8)" }}>
      {Array.from({ length: rows }, (_, i) => (
        <div key={i} className="vc-skel" />
      ))}
    </div>
  );
}

/** Render children only when every query succeeded; any failure -> one banner, no partial render (DoD-18). */
export function QueryGate({ queries, children, rows }: {
  queries: UseQueryResult<unknown>[];
  children: () => ReactNode;
  rows?: number;
}) {
  const failed = queries.find((q) => q.isError);
  if (failed) return <ErrorBanner error={failed.error} onRetry={() => queries.forEach((q) => q.refetch())} />;
  if (queries.some((q) => q.isPending)) return <Skeleton rows={rows} />;
  return <>{children()}</>;
}
