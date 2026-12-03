import {
  BookOpen, ClipboardList, FileText, Gauge, Grid3x3, Phone, ScrollText, Settings, SquareTerminal, TriangleAlert, Variable,
} from "lucide-react";

export const NAV = [
  { to: "/", label: "Overview", icon: Gauge, end: true },
  { to: "/console", label: "Console", icon: SquareTerminal },
  { to: "/calls", label: "Calls", icon: Phone },
  { to: "/matrix", label: "Matrix", icon: Grid3x3 },
  { to: "/failures", label: "Failures", icon: TriangleAlert },
  { to: "/prompt", label: "Prompt", icon: FileText },
  { to: "/variables", label: "Variables", icon: Variable },
  { to: "/retro", label: "Retrospective", icon: ClipboardList },
] as const;
export const NAV_REF = [
  { to: "/plan", label: "Plan", icon: BookOpen },
  { to: "/settings", label: "Settings", icon: Settings },
  { to: "/_kit", label: "UI kit", icon: ScrollText },
] as const;
