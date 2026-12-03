/* snapshotAdapter: static JSON emitted by work/scratch/export_ui_data.py (D-14). */
import { useQuery } from "@tanstack/react-query";
import type { z } from "zod";
import {
  AnchorsSchema, CallsSchema, DocsSchema, FtSchema, MatrixSchema, MetaSchema, PromptSchema,
  SimReportSchema, VariablesSchema,
} from "./schemas";

export class DataError extends Error {
  constructor(public file: string, message: string) {
    super(`${file}: ${message}`);
  }
}

export async function loadJson<S extends z.ZodType>(file: string, schema: S, fetcher: typeof fetch = fetch): Promise<z.infer<S>> {
  const res = await fetcher(`${import.meta.env.BASE_URL}data/${file}`);
  if (!res.ok) throw new DataError(file, `HTTP ${res.status}`);
  let raw: unknown;
  try {
    raw = await res.json();
  } catch {
    throw new DataError(file, "not valid JSON");
  }
  const parsed = schema.safeParse(raw);
  if (!parsed.success) {
    const first = parsed.error.issues[0];
    throw new DataError(file, `schema: ${first?.path.join(".") || "(root)"} ${first?.message ?? ""}`);
  }
  return parsed.data;
}

const q = <S extends z.ZodType>(file: string, schema: S) => () =>
  useQuery({ queryKey: ["data", file], queryFn: () => loadJson(file, schema), staleTime: Infinity, retry: 0 });

export const useMeta = q("meta.json", MetaSchema);
export const usePrompt = q("prompt.json", PromptSchema);
export const useAnchors = q("anchors.json", AnchorsSchema);
export const useMatrix = q("matrix.json", MatrixSchema);
export const useCalls = q("calls.json", CallsSchema);
export const useFt = q("ft.json", FtSchema);
export const useSimReport = q("sim_report.json", SimReportSchema);
export const useVariables = q("variables.json", VariablesSchema);
export const useDocs = q("docs.json", DocsSchema);
