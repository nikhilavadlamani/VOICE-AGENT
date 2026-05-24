"use client";

import type { QueryResponse } from "@/lib/types";

interface ResultsTableProps {
  response: QueryResponse | null;
}

function formatCell(value: unknown): string {
  if (value === null || value === undefined) return "-";
  if (typeof value === "number") {
    return Number.isInteger(value) ? value.toLocaleString() : value.toFixed(2);
  }
  return String(value);
}

export default function ResultsTable({ response }: ResultsTableProps) {
  if (!response || response.columns.length === 0) {
    return (
      <section className="glass-panel p-8">
        <p className="section-title">Results</p>
        <p className="mt-3 text-sm text-slate-500">
          Query results will appear here after analysis.
        </p>
      </section>
    );
  }

  return (
    <section className="glass-panel overflow-hidden p-8">
      <p className="section-title">Results</p>
      <div className="mt-4 overflow-x-auto rounded-2xl border border-slate-200">
        <table className="min-w-full divide-y divide-slate-200 text-sm">
          <thead className="bg-slate-50">
            <tr>
              {response.columns.map((column) => (
                <th
                  key={column}
                  className="px-4 py-3 text-left font-semibold text-slate-600"
                >
                  {column}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 bg-white">
            {response.rows.map((row, index) => (
              <tr key={index} className="hover:bg-slate-50">
                {response.columns.map((column) => (
                  <td key={column} className="px-4 py-3 text-slate-700">
                    {formatCell(row[column])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
