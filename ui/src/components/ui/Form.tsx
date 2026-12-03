import * as RSwitch from "@radix-ui/react-switch";
import { useId, type InputHTMLAttributes, type ReactNode, type SelectHTMLAttributes } from "react";

export function Field({ label, error, help, children, id }: {
  label: string;
  error?: string;
  help?: ReactNode;
  id: string;
  children: ReactNode;
}) {
  return (
    <div className="vc-field">
      <label htmlFor={id}>{label}</label>
      {children}
      {error ? (
        <span className="vc-error-text" id={`${id}-err`} role="alert">
          {error}
        </span>
      ) : help ? (
        <span className="vc-italic-help">{help}</span>
      ) : null}
    </div>
  );
}

export function Input({ label, error, help, ...rest }: InputHTMLAttributes<HTMLInputElement> & { label: string; error?: string; help?: ReactNode }) {
  const id = useId();
  return (
    <Field label={label} error={error} help={help} id={id}>
      <input id={id} className="vc-input" aria-invalid={error ? true : undefined} aria-describedby={error ? `${id}-err` : undefined} {...rest} />
    </Field>
  );
}

export function Select({ label, options, ...rest }: SelectHTMLAttributes<HTMLSelectElement> & {
  label: string;
  options: { value: string; label: string }[];
}) {
  const id = useId();
  return (
    <Field label={label} id={id}>
      <select id={id} className="vc-select" {...rest}>
        {options.map((o) => (
          <option key={o.value} value={o.value}>
            {o.label}
          </option>
        ))}
      </select>
    </Field>
  );
}

export function Toggle({ checked, onChange, label, disabled }: { checked: boolean; onChange: (v: boolean) => void; label: string; disabled?: boolean }) {
  return (
    <RSwitch.Root className="vc-toggle" checked={checked} onCheckedChange={onChange} aria-label={label} disabled={disabled}>
      <RSwitch.Thumb className="vc-toggle-knob" />
    </RSwitch.Root>
  );
}
