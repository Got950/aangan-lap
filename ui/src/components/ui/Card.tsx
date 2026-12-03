import type { ReactNode } from "react";

export function Card({ title, action, children, className = "", id }: {
  title?: ReactNode;
  action?: ReactNode;
  children?: ReactNode;
  className?: string;
  id?: string;
}) {
  return (
    <section className={`vc-card ${className}`} aria-labelledby={id ? `${id}-title` : undefined}>
      {title ? (
        <div className="vc-card-head">
          <h2 id={id ? `${id}-title` : undefined}>{title}</h2>
          {action ? <div className="vc-action">{action}</div> : null}
        </div>
      ) : null}
      {children}
    </section>
  );
}
