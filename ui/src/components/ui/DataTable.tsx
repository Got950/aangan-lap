import {
  flexRender, getCoreRowModel, getPaginationRowModel, getSortedRowModel, useReactTable,
  type ColumnDef, type SortingState,
} from "@tanstack/react-table";
import { ChevronDown, ChevronLeft, ChevronRight, ChevronsUpDown, ChevronUp } from "lucide-react";
import { useEffect, useState } from "react";
import { useUi } from "../../lib/store";
import { Button } from "./Button";
import { EmptyState } from "./Feedback";

export function DataTable<T>({ data, columns, onRowClick, empty = "No rows.", label, initialSort, paginate = true }: {
  data: T[];
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  columns: ColumnDef<T, any>[];
  onRowClick?: (row: T) => void;
  empty?: string;
  label: string;
  initialSort?: SortingState;
  paginate?: boolean;
}) {
  const pageSize = useUi((s) => s.pageSize);
  const setPageSize = useUi((s) => s.setPageSize);
  const [sorting, setSorting] = useState<SortingState>(initialSort ?? []);
  const [pageIndex, setPageIndex] = useState(0);
  useEffect(() => setPageIndex(0), [data, pageSize]);
  const table = useReactTable({
    data,
    columns,
    state: { sorting, pagination: { pageIndex, pageSize: paginate ? pageSize : Math.max(data.length, 1) } },
    onSortingChange: setSorting,
    sortDescFirst: false,
    onPaginationChange: (u) => {
      const next = typeof u === "function" ? u({ pageIndex, pageSize }) : u;
      setPageIndex(next.pageIndex);
    },
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    getPaginationRowModel: getPaginationRowModel(),
  });
  const total = data.length;
  const from = total === 0 ? 0 : pageIndex * pageSize + 1;
  const to = Math.min(total, (pageIndex + 1) * pageSize);

  return (
    <div className="vc-table-wrap">
      <table className="vc-table" aria-label={label}>
        <thead>
          {table.getHeaderGroups().map((hg) => (
            <tr key={hg.id}>
              {hg.headers.map((h) => {
                const dir = h.column.getIsSorted();
                const sortable = h.column.getCanSort();
                return (
                  <th key={h.id} scope="col" aria-sort={dir === "asc" ? "ascending" : dir === "desc" ? "descending" : sortable ? "none" : undefined}>
                    {sortable ? (
                      <button onClick={h.column.getToggleSortingHandler()}>
                        {flexRender(h.column.columnDef.header, h.getContext())}
                        {dir === "asc" ? <ChevronUp aria-hidden /> : dir === "desc" ? <ChevronDown aria-hidden /> : <ChevronsUpDown aria-hidden />}
                      </button>
                    ) : (
                      flexRender(h.column.columnDef.header, h.getContext())
                    )}
                  </th>
                );
              })}
            </tr>
          ))}
        </thead>
        <tbody>
          {table.getRowModel().rows.map((r) => (
            <tr
              key={r.id}
              data-href={onRowClick ? "" : undefined}
              onClick={onRowClick ? () => onRowClick(r.original) : undefined}
              onKeyDown={onRowClick ? (e) => e.key === "Enter" && onRowClick(r.original) : undefined}
              tabIndex={onRowClick ? 0 : undefined}
            >
              {r.getVisibleCells().map((c) => (
                <td key={c.id}>{flexRender(c.column.columnDef.cell, c.getContext())}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {total === 0 ? <EmptyState title={empty} /> : null}
      {paginate && total > 0 ? (
        <div className="vc-table-foot">
          <label>
            Rows per page{" "}
            <select className="vc-select" value={pageSize} onChange={(e) => setPageSize(Number(e.target.value))} aria-label="Rows per page">
              {[10, 25, 50, 100].map((n) => (
                <option key={n} value={n}>
                  {n}
                </option>
              ))}
            </select>
          </label>
          <span aria-live="polite" className="vc-num">
            {from} - {to} of {total}
          </span>
          <Button variant="ghost" icon size="sm" aria-label="Previous page" disabled={!table.getCanPreviousPage()} onClick={() => table.previousPage()}>
            <ChevronLeft aria-hidden />
          </Button>
          <Button variant="ghost" icon size="sm" aria-label="Next page" disabled={!table.getCanNextPage()} onClick={() => table.nextPage()}>
            <ChevronRight aria-hidden />
          </Button>
        </div>
      ) : null}
    </div>
  );
}
