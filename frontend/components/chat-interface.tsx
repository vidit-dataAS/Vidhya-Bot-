"use client";

import * as React from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { motion } from "framer-motion";
import {
  Bot,
  Loader2,
  Mic,
  Send,
  ShieldCheck,
  Square,
  User,
  Volume2,
  VolumeX,
} from "lucide-react";
import { api, type ChatResponse, type Language } from "@/lib/api";
import { cancelSpeech, speak, ttsSupported } from "@/lib/speech";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { AgentTrace } from "@/components/agent-trace";
import { QuizCard } from "@/components/quiz-card";
import { cn } from "@/lib/utils";

interface Msg {
  role: "user" | "assistant";
  content: string;
  data?: ChatResponse;
}

const ROLES = ["student", "teacher", "researcher", "professional"];
const LEVELS = ["beginner", "intermediate", "advanced"];

const SUGGESTIONS = [
  "Explain photosynthesis",
  "Create a quiz on Newton's laws",
  "Make a 4-week study plan for Python",
  "प्रकाश संश्लेषण क्या है?",
];

export function ChatInterface() {
  const [messages, setMessages] = React.useState<Msg[]>([]);
  const [input, setInput] = React.useState("");
  const [loading, setLoading] = React.useState(false);
  const [language, setLanguage] = React.useState("en");
  const [role, setRole] = React.useState("student");
  const [level, setLevel] = React.useState("beginner");
  // Loaded live from the backend; empty until it responds. If the backend is
  // unreachable we show a real error instead of substituting static data.
  const [languages, setLanguages] = React.useState<Language[]>([]);
  const [languagesError, setLanguagesError] = React.useState<string | null>(null);
  const [voiceOn, setVoiceOn] = React.useState(false); // auto read-out replies
  const [recording, setRecording] = React.useState(false);
  const [transcribing, setTranscribing] = React.useState(false);
  const endRef = React.useRef<HTMLDivElement>(null);
  const recorderRef = React.useRef<MediaRecorder | null>(null);
  const chunksRef = React.useRef<Blob[]>([]);
  // Browser-capability UI (speechSynthesis) must not render during SSR —
  // the server can't know it exists, and mismatched markup breaks hydration.
  const [mounted, setMounted] = React.useState(false);
  React.useEffect(() => setMounted(true), []);

  React.useEffect(() => {
    api
      .languages()
      .then((l) => {
        setLanguages(l);
        setLanguagesError(null);
      })
      .catch((e) => setLanguagesError(e?.message ?? "Could not load languages."));
  }, []);
  React.useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);
  // Stop any speech when leaving the page.
  React.useEffect(() => () => cancelSpeech(), []);

  // ---- Voice input (Whisper): record mic -> /speech/transcribe ----
  async function toggleRecording() {
    if (recording) {
      recorderRef.current?.stop();
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const rec = new MediaRecorder(stream);
      chunksRef.current = [];
      rec.ondataavailable = (e) => e.data.size && chunksRef.current.push(e.data);
      rec.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        setRecording(false);
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        if (!blob.size) return;
        setTranscribing(true);
        try {
          const r = await api.transcribe(blob, language === "en" ? undefined : language);
          if (r.text) setInput((cur) => (cur ? cur + " " : "") + r.text);
          else
            setMessages((m) => [
              ...m,
              { role: "assistant", content: "🎙️ No speech detected in the recording." },
            ]);
        } catch (e: any) {
          setMessages((m) => [
            ...m,
            { role: "assistant", content: `🎙️ Transcription failed: ${e?.message ?? e}` },
          ]);
        } finally {
          setTranscribing(false);
        }
      };
      rec.start();
      recorderRef.current = rec;
      setRecording(true);
    } catch (e: any) {
      setMessages((m) => [
        ...m,
        { role: "assistant", content: `🎙️ Microphone unavailable: ${e?.message ?? e}` },
      ]);
    }
  }

  async function send(text?: string) {
    const query = (text ?? input).trim();
    if (!query || loading) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", content: query }]);
    setLoading(true);
    try {
      const res = await api.chat({
        query,
        language,
        role,
        level,
        auto_detect_language: true,
      });
      setMessages((m) => [
        ...m,
        { role: "assistant", content: res.response, data: res },
      ]);
      if (voiceOn) speak(res.response, res.language || language);
    } catch (e: any) {
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          content: `⚠️ Could not reach the backend. Make sure it is running on port 8000.\n\n\`${e?.message ?? e}\``,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex h-[calc(100vh-4rem)] flex-col">
      {/* controls */}
      <div className="flex flex-wrap items-center gap-2 border-b border-border/50 bg-background/50 px-4 py-3 text-sm backdrop-blur-xl">
        {languagesError ? (
          <span role="alert" className="flex items-center gap-1.5 text-red-500">
            Languages unavailable: {languagesError}
          </span>
        ) : (
          <Selector label="Language" value={language} onChange={setLanguage}
            options={
              languages.length
                ? languages.map((l) => ({ value: l.code, label: `${l.name} (${l.native})` }))
                : [{ value: "en", label: "Loading languages…" }]
            } />
        )}
        <Selector label="Role" value={role} onChange={setRole}
          options={ROLES.map((r) => ({ value: r, label: r }))} />
        <Selector label="Level" value={level} onChange={setLevel}
          options={LEVELS.map((l) => ({ value: l, label: l }))} />
        {mounted && ttsSupported() && (
          <button
            type="button"
            onClick={() => {
              cancelSpeech();
              setVoiceOn((v) => !v);
            }}
            title={voiceOn ? "Voice assistant on — reads replies aloud" : "Voice assistant off"}
            aria-pressed={voiceOn}
            className={cn(
              "ml-auto flex cursor-pointer items-center gap-1.5 rounded-md border px-2.5 py-1 transition-colors duration-150",
              voiceOn
                ? "border-primary bg-primary/10 text-primary"
                : "border-border hover:bg-accent"
            )}
          >
            {voiceOn ? <Volume2 className="h-4 w-4" /> : <VolumeX className="h-4 w-4" />}
            <span>Voice</span>
          </button>
        )}
      </div>

      {/* messages */}
      <div className="flex-1 overflow-y-auto px-4 py-6">
        <div className="mx-auto max-w-3xl space-y-6">
          {messages.length === 0 && (
            <motion.div
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4 }}
              className="py-12 text-center"
            >
              <div className="relative mx-auto mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-sky-400 via-primary to-blue-700 text-white shadow-[0_12px_40px_-8px_hsl(var(--primary)/0.5)]">
                <Bot className="h-8 w-8" />
                <span className="absolute inset-0 -z-10 rounded-2xl bg-primary/40 blur-xl" />
              </div>
              <h2 className="text-2xl font-bold tracking-tight">
                Ask me <span className="gradient-text">anything</span> to learn
              </h2>
              <p className="mt-2 text-muted-foreground">
                Type in any supported language — I auto-detect and respond in kind.
              </p>
              <div className="mt-7 flex flex-wrap justify-center gap-2">
                {SUGGESTIONS.map((s) => (
                  <button
                    key={s}
                    onClick={() => send(s)}
                    className="cursor-pointer rounded-full border border-border bg-card/50 px-4 py-2 text-sm backdrop-blur transition-all duration-200 hover:-translate-y-0.5 hover:border-primary/50 hover:bg-accent hover:shadow-[0_8px_24px_-10px_hsl(var(--primary)/0.5)]"
                  >
                    {s}
                  </button>
                ))}
              </div>
            </motion.div>
          )}

          {messages.map((m, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.25 }}
              className={cn("flex gap-3", m.role === "user" && "flex-row-reverse")}
            >
              <div className={cn(
                "flex h-8 w-8 shrink-0 items-center justify-center rounded-full",
                m.role === "user"
                  ? "bg-secondary"
                  : "bg-gradient-to-br from-primary to-blue-700 text-white shadow-[0_4px_14px_-4px_hsl(var(--primary)/0.5)]"
              )}>
                {m.role === "user" ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
              </div>
              <div className={cn("max-w-[85%] rounded-2xl px-4 py-3",
                m.role === "user"
                  ? "bg-primary text-primary-foreground shadow-[0_8px_24px_-10px_hsl(var(--primary)/0.6)]"
                  : "border border-border bg-card/80 backdrop-blur-sm")}>
                {m.role === "assistant" ? (
                  <>
                    <div className="prose-chat text-sm">
                      <ReactMarkdown remarkPlugins={[remarkGfm]}>{m.content}</ReactMarkdown>
                    </div>
                    {m.data && <Meta data={m.data} text={m.content} />}
                    {m.data?.quiz?.questions?.length ? <QuizCard quiz={m.data.quiz} /> : null}
                    {m.data?.trace?.length ? <AgentTrace trace={m.data.trace} /> : null}
                  </>
                ) : (
                  <p className="whitespace-pre-wrap text-sm">{m.content}</p>
                )}
              </div>
            </motion.div>
          ))}

          {loading && (
            <div className="flex items-center gap-3 text-muted-foreground">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-gradient-to-br from-primary to-blue-700 text-white">
                <Bot className="h-4 w-4" />
              </div>
              <span className="flex items-center gap-2 text-sm">
                <span className="flex gap-1" aria-hidden>
                  <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-primary [animation-delay:0ms]" />
                  <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-primary [animation-delay:150ms]" />
                  <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-primary [animation-delay:300ms]" />
                </span>
                Agents collaborating…
              </span>
            </div>
          )}
          <div ref={endRef} />
        </div>
      </div>

      {/* composer */}
      <div className="border-t border-border/50 bg-background/50 p-4 backdrop-blur-xl">
        <div className="mx-auto flex max-w-3xl items-end gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                send();
              }
            }}
            rows={1}
            placeholder="Ask Vidhya Bot…"
            aria-label="Message Vidhya Bot"
            className="max-h-40 flex-1 resize-none rounded-xl border border-border bg-card/60 px-4 py-3 text-sm shadow-sm backdrop-blur transition-all focus-visible:border-primary/50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          />
          <Button
            size="icon"
            variant={recording ? "default" : "outline"}
            disabled={transcribing}
            onClick={toggleRecording}
            aria-label={recording ? "Stop recording" : "Speak your question"}
            title={recording ? "Stop recording" : "Speak your question (Whisper)"}
            className={cn(recording && "animate-pulse bg-red-500 hover:bg-red-600")}
          >
            {transcribing ? (
              <Loader2 className="h-5 w-5 animate-spin" />
            ) : recording ? (
              <Square className="h-5 w-5" />
            ) : (
              <Mic className="h-5 w-5" />
            )}
          </Button>
          <Button
            size="icon"
            variant="gradient"
            disabled={loading || !input.trim()}
            onClick={() => send()}
            aria-label="Send message"
          >
            <Send className="h-5 w-5" />
          </Button>
        </div>
      </div>
    </div>
  );
}

function Meta({ data, text }: { data: ChatResponse; text: string }) {
  const risk = data.quality?.hallucination_risk;
  return (
    <div className="mt-2 flex flex-wrap items-center gap-2">
      <Badge variant="outline" className="capitalize">intent: {data.intent}</Badge>
      <Badge variant="outline">lang: {data.language}</Badge>
      {risk && (
        <Badge variant="outline" className="gap-1">
          <ShieldCheck className="h-3 w-3" /> risk: {risk}
        </Badge>
      )}
      {data.sources?.length ? (
        <Badge variant="outline">{data.sources.length} source(s)</Badge>
      ) : null}
      {ttsSupported() && (
        <button
          type="button"
          onClick={() => speak(text, data.language)}
          title="Read this answer aloud"
          className="flex cursor-pointer items-center gap-1 rounded-full border border-border px-2 py-0.5 text-xs transition-colors hover:bg-accent"
        >
          <Volume2 className="h-3 w-3" /> Listen
        </button>
      )}
    </div>
  );
}

function Selector({
  label, value, onChange, options,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  options: { value: string; label: string }[];
}) {
  return (
    <label className="flex items-center gap-1.5">
      <span className="text-muted-foreground">{label}:</span>
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="cursor-pointer rounded-md border border-border bg-background px-2 py-1 capitalize focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
      >
        {options.map((o) => (
          <option key={o.value} value={o.value}>{o.label}</option>
        ))}
      </select>
    </label>
  );
}
