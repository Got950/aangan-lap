import { Loader2 } from "lucide-react";
import type { ButtonHTMLAttributes, ReactNode } from "react";

type Variant = "primary" | "outlined" | "secondary" | "ghost" | "destructive";

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: "sm" | "md";
  icon?: boolean;
  loading?: boolean;
  children?: ReactNode;
}

export function Button({ variant = "secondary", size = "md", icon, loading, className = "", disabled, children, ...rest }: ButtonProps) {
  const cls = ["vc-btn", `vc-btn--${variant}`, size === "sm" && "vc-btn--sm", icon && "vc-btn--icon", className]
    .filter(Boolean)
    .join(" ");
  return (
    <button
      type="button"
      className={cls}
      disabled={disabled || loading}
      data-loading={loading || undefined}
      aria-busy={loading || undefined}
      {...rest}
    >
      {loading ? <Loader2 className="vc-spin" aria-hidden /> : null}
      {children}
    </button>
  );
}
