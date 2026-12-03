import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { DataTable } from "../components/ui/DataTable";
import { QueryGate } from "../components/ui/Feedback";
import { ExitPill, ExpectedExit } from "../components/ui/StatusPill";
import { highlightEcho, parseTranscript } from "../features/console/ConsolePage";

describe("DataTable", () => {
  const rows = [{ id: "T-2", n: 2 }, { id: "T-10", n: 10 }, { id: "T-1", n: 1 }];
  const cols = [{ accessorKey: "id", header: "ID" }, { accessorKey: "n", header: "N" }];

  it("sorts with aria-sort and renders an empty state", async () => {
    const { rerender } = render(<DataTable label="t" data={rows} columns={cols} />);
    const th = screen.getByRole("columnheader", { name: /N/ });
    expect(th).toHaveAttribute("aria-sort", "none");
    await userEvent.click(within(th).getByRole("button"));
    expect(th).toHaveAttribute("aria-sort", "ascending");
    const cells = screen.getAllByRole("row").slice(1).map((r) => within(r).getAllByRole("cell")[1]!.textContent);
    expect(cells).toEqual(["1", "2", "10"]);
    rerender(<DataTable label="t" data={[]} columns={cols} empty="Nothing here." />);
    expect(screen.getByText("Nothing here.")).toBeInTheDocument();
  });
});

describe("QueryGate", () => {
  const q = (p: Partial<{ isError: boolean; isPending: boolean; error: unknown }>) =>
    ({ isError: false, isPending: false, error: null, refetch: () => undefined, ...p }) as never;
  it("shows an error banner and no partial render when any query fails", () => {
    render(<QueryGate queries={[q({}), q({ isError: true, error: new Error("calls.json: schema: bad") })]}>{() => <p>content</p>}</QueryGate>);
    expect(screen.getByRole("alert")).toHaveTextContent("calls.json: schema: bad");
    expect(screen.queryByText("content")).toBeNull();
  });
  it("shows skeleton while pending", () => {
    render(<QueryGate queries={[q({ isPending: true })]}>{() => <p>content</p>}</QueryGate>);
    expect(screen.getByLabelText("Loading")).toBeInTheDocument();
  });
});

describe("ExitPill", () => {
  it("never coerces an unknown exit id", () => {
    render(<ExitPill exit="X-MAYBE" />);
    expect(screen.getByText("UNKNOWN")).toBeInTheDocument();
  });
  it("plan free text is not an UNKNOWN exit", () => {
    render(<ExpectedExit text="yes→continue / no→X-DQ" />);
    expect(screen.queryByText("UNKNOWN")).toBeNull();
    expect(screen.getByText("X-DQ")).toBeInTheDocument();
  });
  it("keeps variant suffix visible", () => {
    render(<ExitPill exit="X-DQ{agri}" />);
    expect(screen.getByText("X-DQ{agri}")).toBeInTheDocument();
  });
});

describe("console helpers", () => {
  it("parses agent/customer transcripts incl. continuation lines", () => {
    const t = parseTranscript("Agent: Hello\nCustomer: haan ji\nbol raha hoon\nassistant: ok");
    expect(t).toEqual([
      { role: "assistant", content: "Hello" },
      { role: "user", content: "haan ji bol raha hoon" },
      { role: "assistant", content: "ok" },
    ]);
  });
  it("highlights echoed values", () => {
    const { container } = render(<p>{highlightEcho("ठीक है, 75 लाख। Okay, a jointly owned flat.")}</p>);
    expect([...container.querySelectorAll("mark")].map((m) => m.textContent)).toEqual(["75 लाख", "jointly", "flat"]);
  });
});
