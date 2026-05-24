"use client";

import { Sparkles } from "lucide-react";

interface AnswerCardProps {
  answer: string;
  intent: string;
  error: string | null;
}

export default function AnswerCard({ answer, intent, error }: AnswerCardProps) {
  return (
    <section className="glass-panel p-8">
      <div className="flex items-center gap-2">
        <Sparkles className="h-5 w-5 text-accent" />
        <p className="section-title">Executive Summary</p>
      </div>

      {intent && (
        <p className="mt-3 text-sm text-slate-500">
          <span className="font-medium text-slate-700">Intent:</span> {intent}
        </p>
      )}

      {error ? (
        <p className="mt-4 rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
          {error}
        </p>
      ) : (
        <p className="mt-4 text-lg leading-8 text-ink-900">
          {answer || "Run a question to generate an executive-ready answer."}
        </p>
      )}
    </section>
  );
}
