import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { DataError, loadJson } from "../lib/api";
import { detectExits, exitBase } from "../lib/exits";
import {
  AnchorsSchema, CallsSchema, DocsSchema, FtSchema, MatrixSchema, MetaSchema, PromptSchema, SimReportSchema, VariablesSchema,
} from "../lib/schemas";

const data = (f: string) => JSON.parse(readFileSync(resolve(process.cwd(), "public/data", f), "utf8"));

describe("exported snapshot matches contracts", () => {
  it.each([
    ["meta.json", MetaSchema], ["prompt.json", PromptSchema], ["anchors.json", AnchorsSchema],
    ["matrix.json", MatrixSchema], ["calls.json", CallsSchema], ["ft.json", FtSchema],
    ["sim_report.json", SimReportSchema], ["variables.json", VariablesSchema], ["docs.json", DocsSchema],
  ] as const)("%s", (file, schema) => {
    const r = schema.safeParse(data(file));
    expect(r.success, r.success ? "" : JSON.stringify(r.error.issues[0])).toBe(true);
  });

  it("no digit run >= 7 outside sha256 fields (PII mask, R-26)", () => {
    for (const f of ["calls.json", "matrix.json", "ft.json"]) {
      const text = JSON.stringify(data(f), (k, v) => (k.includes("sha256") ? "" : v));
      expect(text).not.toMatch(/\d{7,}/);
    }
  });
});

describe("fail-safe parsing (DoD-18)", () => {
  const fake = (body: unknown, ok = true) => (async () => ({ ok, status: ok ? 200 : 404, json: async () => body })) as unknown as typeof fetch;

  it("rejects a call row without evidence_class", async () => {
    const row = { ...data("calls.json")[0] };
    delete row.evidence_class;
    await expect(loadJson("calls.json", CallsSchema, fake([row]))).rejects.toBeInstanceOf(DataError);
  });
  it("rejects simulation rows labelled live", async () => {
    await expect(loadJson("sim_report.json", SimReportSchema, fake({ ...data("sim_report.json"), evidence_class: "live" }))).rejects.toThrow(/schema/);
  });
  it("surfaces HTTP errors", async () => {
    await expect(loadJson("calls.json", CallsSchema, fake(null, false))).rejects.toThrow(/HTTP 404/);
  });
});

describe("exit detection", () => {
  const anchors = data("anchors.json");
  it("detects EN and HI anchors", () => {
    expect(detectExits("Thank you. A senior loan expert will call you back shortly.", anchors)).toEqual(["X-HANDOFF"]);
    expect(detectExits("माफ़ कीजिए, आप अभी इस ऑफ़र के लिए एलिजिबल नहीं हैं।", anchors)).toEqual(["X-DQ"]);
    expect(detectExits("Do you have the original property papers?", anchors)).toEqual([]);
  });
  it("tolerates curly apostrophes and case", () => {
    expect(detectExits("SO WE’LL LEAVE IT HERE FOR NOW", anchors)).toEqual(["X-CAP-DECLINED"]);
  });
  it("strips variant suffix", () => expect(exitBase("X-DQ{agri}")).toBe("X-DQ"));
});
