import type { ReactNode } from "react";

export function SegmentedChips<T extends string>({ options, value, onChange, label }: {
  options: readonly T[] | { value: T; label: ReactNode }[];
  value: T;
  onChange: (v: T) => void;
  label: string;
}) {
  const opts = (options as (T | { value: T; label: ReactNode })[]).map((o) =>
    typeof o === "string" ? { value: o, label: o } : o,
  );
  return (
    <div className="vc-chips" role="group" aria-label={label}>
      {opts.map((o) => (
        <button key={o.value} type="button" className="vc-chip" aria-pressed={o.value === value} onClick={() => onChange(o.value)}>
          {o.label}
        </button>
      ))}
    </div>
  );
}

export function LegendPill({ color, label, value, active = true, onToggle }: {
  color: string;
  label: string;
  value: ReactNode;
  active?: boolean;
  onToggle?: () => void;
}) {
  return (
    <button type="button" className="vc-legend" aria-pressed={active} onClick={onToggle}>
      <span className="vc-dot" style={{ background: color }} aria-hidden />
      <span>{label}:</span>
      <b>{value}</b>
    </button>
  );
}
