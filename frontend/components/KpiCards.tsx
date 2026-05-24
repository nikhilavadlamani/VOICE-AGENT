"use client";

import type { QueryResponse } from "@/lib/types";

interface KpiCardsProps {
  response: QueryResponse | null;
}

function formatValue(value: unknown): string {
  if (value === null || value === undefined) return "-";
  if (typeof value === "number") {
    return Number.isInteger(value) ? value.toLocaleString() : value.toFixed(2);
  }
  return String(value);
}

export default function KpiCards({ response }: KpiCardsProps) {
  if (!response || response.rows.length === 0) return null;

  const firstRow = response.rows[0];
  const entries = Object.entries(firstRow).slice(0, 4);

  return (
    <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
      {entries.map(([key, value]) => (
        <article
          key={key}
          className="glass-panel border border-slate-100 p-5"
        >
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            {key}
          </p>
          <p className="mt-3 text-3xl font-semibold text-ink-950">
            {formatValue(value)}
          </p>
        </article>
      ))}
      <article className="glass-panel border border-slate-100 p-5">
        <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
          Rows Returned
        </p>
        <p className="mt-3 text-3xl font-semibold text-ink-950">
          {response.row_count.toLocaleString()}
        </p>
      </article>
    </section>
  );
}
