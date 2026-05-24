"use client";

import { Code2 } from "lucide-react";

interface SqlPanelProps {
  sql: string;
  notes: string[];
}

export default function SqlPanel({ sql, notes }: SqlPanelProps) {
  return (
    <section className="glass-panel p-8">
      <div className="flex items-center gap-2">
        <Code2 className="h-5 w-5 text-accent" />
        <p className="section-title">Generated SQL</p>
      </div>

      <pre className="mt-4 overflow-x-auto rounded-2xl bg-ink-950 p-5 text-sm leading-7 text-slate-100">
        {sql || "SQL will appear here after analysis."}
      </pre>

      {notes.length > 0 && (
        <ul className="mt-4 space-y-2 text-sm text-slate-600">
          {notes.map((note) => (
            <li key={note} className="rounded-xl bg-slate-50 px-3 py-2">
              {note}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
