"use client";

import { useCallback, useEffect, useState } from "react";
import AnswerCard from "@/components/AnswerCard";
import Header from "@/components/Header";
import KpiCards from "@/components/KpiCards";
import QueryBar from "@/components/QueryBar";
import ResultsTable from "@/components/ResultsTable";
import SqlPanel from "@/components/SqlPanel";
import VoicePanel from "@/components/VoicePanel";
import { fetchHealth, runQuery, runVoiceQuery } from "@/lib/api";
import type { HealthResponse, QueryResponse } from "@/lib/types";

export default function HomePage() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<QueryResponse | null>(null);
  const [transcript, setTranscript] = useState("");
  const [audioBase64, setAudioBase64] = useState<string | null>(null);
  const [globalError, setGlobalError] = useState<string | null>(null);

  useEffect(() => {
    fetchHealth()
      .then(setHealth)
      .catch(() => setHealth(null));
  }, []);

  const handleSubmit = useCallback(async () => {
    const trimmed = question.trim();
    if (!trimmed) return;

    setLoading(true);
    setGlobalError(null);
    setAudioBase64(null);

    try {
      const result = await runQuery(trimmed);
      setResponse(result);
      if (result.error) setGlobalError(result.error);
    } catch (error) {
      setGlobalError(error instanceof Error ? error.message : "Query failed.");
    } finally {
      setLoading(false);
    }
  }, [question]);

  const handleVoiceResult = useCallback(async (blob: Blob) => {
    setLoading(true);
    setGlobalError(null);
    setAudioBase64(null);

    try {
      const result = await runVoiceQuery(blob);
      setResponse(result);
      setTranscript(result.transcript);
      setQuestion(result.transcript);
      setAudioBase64(result.audio_base64);
      if (result.error) setGlobalError(result.error);
    } catch (error) {
      setGlobalError(error instanceof Error ? error.message : "Voice query failed.");
    } finally {
      setLoading(false);
    }
  }, []);

  return (
    <main className="mx-auto min-h-screen max-w-7xl px-4 py-8 lg:px-8">
      <div className="space-y-6">
        <Header health={health} />

        <div className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
          <QueryBar
            question={question}
            loading={loading}
            onQuestionChange={setQuestion}
            onSubmit={handleSubmit}
            onSuggestion={setQuestion}
          />
          <VoicePanel
            loading={loading}
            transcript={transcript}
            onVoiceResult={handleVoiceResult}
            audioBase64={audioBase64}
          />
        </div>

        {globalError && (
          <div className="rounded-2xl border border-rose-200 bg-rose-50 px-5 py-4 text-sm text-rose-700">
            {globalError}
          </div>
        )}

        <AnswerCard
          answer={response?.answer || ""}
          intent={response?.intent || ""}
          error={response?.error || null}
        />

        <KpiCards response={response} />

        <div className="grid gap-6 xl:grid-cols-2">
          <SqlPanel sql={response?.sql || ""} notes={response?.validation_notes || []} />
          <ResultsTable response={response} />
        </div>
      </div>
    </main>
  );
}
