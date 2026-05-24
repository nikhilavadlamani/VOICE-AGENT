"use client";

import { useEffect, useRef, useState } from "react";
import { Loader2, Mic, Square, Volume2 } from "lucide-react";

interface VoicePanelProps {
  loading: boolean;
  transcript: string;
  onVoiceResult: (blob: Blob) => void;
  audioBase64: string | null;
}

export default function VoicePanel({
  loading,
  transcript,
  onVoiceResult,
  audioBase64,
}: VoicePanelProps) {
  const [recording, setRecording] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  useEffect(() => {
    if (!audioBase64 || !audioRef.current) return;
    audioRef.current.src = `data:audio/mpeg;base64,${audioBase64}`;
    void audioRef.current.play().catch(() => undefined);
  }, [audioBase64]);

  async function startRecording() {
    setError(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream, { mimeType: "audio/webm" });
      chunksRef.current = [];
      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) chunksRef.current.push(event.data);
      };
      recorder.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        stream.getTracks().forEach((track) => track.stop());
        onVoiceResult(blob);
      };
      mediaRecorderRef.current = recorder;
      recorder.start();
      setRecording(true);
    } catch {
      setError("Microphone access is required for voice queries.");
    }
  }

  function stopRecording() {
    mediaRecorderRef.current?.stop();
    setRecording(false);
  }

  return (
    <section className="glass-panel p-8">
      <p className="section-title">Voice Assistant</p>
      <h2 className="mt-2 text-2xl font-semibold text-ink-950">Speak your question</h2>
      <p className="mt-2 text-sm text-slate-600">
        Record a question and receive a spoken executive summary powered by the SQL agent.
      </p>

      <div className="mt-6 flex flex-wrap items-center gap-3">
        {!recording ? (
          <button
            type="button"
            onClick={startRecording}
            disabled={loading}
            className="inline-flex items-center gap-2 rounded-2xl bg-accent px-5 py-3 text-sm font-semibold text-white transition hover:bg-blue-600 disabled:opacity-60"
          >
            <Mic className="h-4 w-4" />
            Start Recording
          </button>
        ) : (
          <button
            type="button"
            onClick={stopRecording}
            className="inline-flex items-center gap-2 rounded-2xl bg-rose-600 px-5 py-3 text-sm font-semibold text-white"
          >
            <Square className="h-4 w-4" />
            Stop & Analyze
          </button>
        )}

        {loading && (
          <span className="inline-flex items-center gap-2 text-sm text-slate-500">
            <Loader2 className="h-4 w-4 animate-spin" />
            Processing voice query...
          </span>
        )}

        {audioBase64 && (
          <button
            type="button"
            onClick={() => audioRef.current?.play()}
            className="inline-flex items-center gap-2 rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-700"
          >
            <Volume2 className="h-4 w-4" />
            Replay Answer
          </button>
        )}
      </div>

      {error && <p className="mt-4 text-sm text-rose-600">{error}</p>}

      <div className="mt-6 rounded-2xl border border-slate-200 bg-slate-50 p-4">
        <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
          Transcript
        </p>
        <p className="mt-2 text-sm leading-relaxed text-slate-700">
          {transcript || "Your spoken question will appear here after recording."}
        </p>
      </div>

      <audio ref={audioRef} className="hidden" />
    </section>
  );
}
