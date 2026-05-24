"use client";

import { Activity, Database, Mic, Sparkles } from "lucide-react";
import type { HealthResponse } from "@/lib/types";

interface HeaderProps {
  health: HealthResponse | null;
}

function StatusDot({ status }: { status: string }) {
  const ok = status === "ok" || status === "configured";
  return (
    <span
      className={`inline-block h-2 w-2 rounded-full ${ok ? "bg-success" : "bg-warning"}`}
    />
  );
}

export default function Header({ health }: HeaderProps) {
  return (
    <header className="glass-panel flex flex-col gap-6 p-8 lg:flex-row lg:items-center lg:justify-between">
      <div>
        <p className="section-title">Executive Analytics</p>
        <h1 className="mt-2 font-display text-4xl font-semibold text-ink-950">
          Healthcare Intelligence Console
        </h1>
        <p className="mt-3 max-w-2xl text-base leading-relaxed text-slate-600">
          Ask business questions in plain language or by voice. The SQL agent selects
          the right healthcare data, validates the query, and returns executive-ready insights.
        </p>
      </div>

      <div className="grid gap-3 sm:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white px-4 py-3">
          <div className="flex items-center gap-2 text-sm font-medium text-slate-700">
            <Database className="h-4 w-4 text-accent" />
            BigQuery
            <StatusDot status={health?.services.bigquery || "unknown"} />
          </div>
          <p className="mt-1 truncate text-xs text-slate-500">
            {health?.bigquery_table || "Connecting..."}
          </p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white px-4 py-3">
          <div className="flex items-center gap-2 text-sm font-medium text-slate-700">
            <Sparkles className="h-4 w-4 text-accent" />
            Gemini
            <StatusDot status={health?.services.gemini || "unknown"} />
          </div>
          <p className="mt-1 truncate text-xs text-slate-500">
            {health?.gemini_model || "Model pending"}
          </p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white px-4 py-3">
          <div className="flex items-center gap-2 text-sm font-medium text-slate-700">
            <Mic className="h-4 w-4 text-accent" />
            Speech
            <StatusDot status={health?.services.speech || "unknown"} />
          </div>
          <p className="mt-1 text-xs text-slate-500">Google STT / TTS</p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white px-4 py-3">
          <div className="flex items-center gap-2 text-sm font-medium text-slate-700">
            <Activity className="h-4 w-4 text-accent" />
            Environment
            <StatusDot status={health?.status || "unknown"} />
          </div>
          <p className="mt-1 text-xs text-slate-500">
            {health?.environment || "Checking..."}
          </p>
        </div>
      </div>
    </header>
  );
}
