import { create } from "zustand";
import { persist } from "zustand/middleware";

export type Theme = "dark" | "light";

const osTheme = (): Theme =>
  typeof window !== "undefined" && window.matchMedia?.("(prefers-color-scheme: light)").matches ? "light" : "dark";

interface UiState {
  theme: Theme;
  pageSize: number;
  collapsed: Record<string, boolean>;
  setTheme: (t: Theme) => void;
  toggleTheme: () => void;
  setPageSize: (n: number) => void;
  toggleCollapsed: (id: string) => void;
}

/** Persisted: theme, page size, collapsed sections (kit §6). Never the LLM key (R-26). */
export const useUi = create<UiState>()(
  persist(
    (set, get) => ({
      theme: osTheme(),
      pageSize: 25,
      collapsed: {},
      setTheme: (theme) => set({ theme }),
      toggleTheme: () => set({ theme: get().theme === "dark" ? "light" : "dark" }),
      setPageSize: (pageSize) => set({ pageSize }),
      toggleCollapsed: (id) => set({ collapsed: { ...get().collapsed, [id]: !get().collapsed[id] } }),
    }),
    { name: "aangan-console-ui" },
  ),
);

/** In-memory only: LLM endpoint settings for the optional liveAdapter. */
interface LiveState {
  apiKey: string;
  baseUrl: string;
  model: string;
  set: (p: Partial<Pick<LiveState, "apiKey" | "baseUrl" | "model">>) => void;
}
export const useLive = create<LiveState>()((set) => ({
  apiKey: "",
  baseUrl: "https://api.openai.com/v1",
  model: "gpt-4.1",
  set: (p) => set(p),
}));
