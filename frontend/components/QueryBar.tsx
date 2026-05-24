"use client";

import { Loader2, SendHorizontal } from "lucide-react";

const SUGGESTIONS = [
  "What is the average billing amount by medical condition?",
  "Which hospitals have the highest number of emergency admissions?",
  "Show top 5 doctors by patient count.",
  "What percentage of test results are abnormal?",
];

interface QueryBarProps {
  question: string;
  loading: boolean;
  onQuestionChange: (value: string) => void;
  onSubmit: () => void;
  onSuggestion: (value: string) => void;
}

export default function QueryBar({
  question,
  loading,
  onQuestionChange,
  onSubmit,
  onSuggestion,
}: QueryBarProps) {
  return (
    <section className="glass-panel p-8">
      <p className="section-title">Ask Your Data</p>
      <h2 className="mt-2 text-2xl font-semibold text-ink-950">
        What would you like to know?
      </h2>

      <div className="mt-6 flex flex-col gap-4 lg:flex-row">
        <input
          value={question}
          onChange={(event) => onQuestionChange(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter" && !loading) onSubmit();
          }}
          placeholder="e.g. Compare average billing by admission type"
          className="flex-1 rounded-2xl border border-slate-200 bg-white px-5 py-4 text-base outline-none ring-accent/30 transition focus:ring-4"
        />
        <button
          type="button"
          onClick={onSubmit}
          disabled={loading || !question.trim()}
          className="inline-flex items-center justify-center gap-2 rounded-2xl bg-ink-950 px-6 py-4 text-sm font-semibold text-white transition hover:bg-ink-800 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {loading ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <SendHorizontal className="h-4 w-4" />
          )}
          Analyze
        </button>
      </div>

      <div className="mt-5 flex flex-wrap gap-2">
        {SUGGESTIONS.map((item) => (
          <button
            key={item}
            type="button"
            onClick={() => onSuggestion(item)}
            className="rounded-full border border-slate-200 bg-white px-4 py-2 text-sm text-slate-600 transition hover:border-accent hover:text-accent"
          >
            {item}
          </button>
        ))}
      </div>
    </section>
  );
}
