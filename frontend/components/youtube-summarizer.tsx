"use client";

import * as React from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { motion } from "framer-motion";
import {
  AlertCircle,
  Database,
  Loader2,
  ShieldCheck,
  Sparkles,
  Youtube,
} from "lucide-react";
import { api, type Language, type YouTubeSummarizeResponse } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AgentTrace } from "@/components/agent-trace";

const LEVELS = ["beginner", "intermediate", "advanced"];

export function YouTubeSummarizer() {
  const [url, setUrl] = React.useState("");
  const [language, setLanguage] = React.useState("en");
  const [level, setLevel] = React.useState("beginner");
  // Loaded live from the backend; a load failure surfaces as a real error.
  const [languages, setLanguages] = React.useState<Language[]>([]);
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);
  const [result, setResult] = React.useState<YouTubeSummarizeResponse | null>(null);

  React.useEffect(() => {
    api
      .languages()
      .then(setLanguages)
      .catch((e) => setError(e?.message ?? "Could not load languages from the backend."));
  }, []);

  async function summarize() {
    if (!url.trim() || loading) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const res = await api.summarizeYouTube({
        url: url.trim(),
        language,
        level,
        ingest: true,
      });
      setResult(res);
    } catch (e: any) {
      setError(e?.message ?? "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-3xl px-4 py-10">
      <motion.div
        initial={{ opacity: 0, y: 14 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.35 }}
        className="mb-8 text-center"
      >
        <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl border border-red-500/20 bg-gradient-to-br from-red-500/15 to-rose-500/10 text-red-500 shadow-[0_12px_36px_-10px_rgb(239_68_68/0.45)]">
          <Youtube className="h-8 w-8" />
        </div>
        <h1 className="text-3xl font-bold tracking-tight md:text-4xl">
          YouTube Video <span className="gradient-text">Summarizer</span>
        </h1>
        <p className="mt-2 text-muted-foreground">
          Paste a video link. Agents fetch the transcript, summarise it in your
          language, and add it to the knowledge base so you can ask follow-ups in chat.
        </p>
      </motion.div>

      {/* input */}
      <Card className="shadow-[0_16px_50px_-20px_hsl(var(--primary)/0.25)]">
        <CardContent className="space-y-3 pt-6">
          <input
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && summarize()}
            placeholder="https://www.youtube.com/watch?v=…"
            aria-label="YouTube video URL"
            className="w-full rounded-lg border border-border bg-background px-4 py-3 text-sm transition-shadow focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          />
          <div className="flex flex-wrap items-center gap-3 text-sm">
            <label className="flex items-center gap-1.5">
              <span className="text-muted-foreground">Language:</span>
              <select value={language} onChange={(e) => setLanguage(e.target.value)}
                className="cursor-pointer rounded-md border border-border bg-background px-2 py-1 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring">
                {languages.length ? (
                  languages.map((l) => (
                    <option key={l.code} value={l.code}>{l.name} ({l.native})</option>
                  ))
                ) : (
                  <option value="en">Loading languages…</option>
                )}
              </select>
            </label>
            <label className="flex items-center gap-1.5">
              <span className="text-muted-foreground">Level:</span>
              <select value={level} onChange={(e) => setLevel(e.target.value)}
                className="cursor-pointer rounded-md border border-border bg-background px-2 py-1 capitalize focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring">
                {LEVELS.map((l) => <option key={l} value={l}>{l}</option>)}
              </select>
            </label>
            <Button className="ml-auto" disabled={loading || !url.trim()} onClick={summarize}>
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
              {loading ? "Summarising…" : "Summarise"}
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* error */}
      {error && (
        <Card className="mt-4 border-red-500/40" role="alert">
          <CardContent className="flex items-start gap-2 pt-6 text-sm">
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-red-500" />
            <span>{error}</span>
          </CardContent>
        </Card>
      )}

      {/* result */}
      {result && (
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}>
          <Card className="mt-6">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Youtube className="h-5 w-5 text-red-500" />
                {result.title ?? "Video summary"}
              </CardTitle>
              <div className="flex flex-wrap gap-2 pt-1">
                <Badge variant="outline">lang: {result.language}</Badge>
                <Badge variant="outline">
                  {result.transcript_chars.toLocaleString()} transcript chars
                </Badge>
                {result.quality?.hallucination_risk && (
                  <Badge variant="outline" className="gap-1">
                    <ShieldCheck className="h-3 w-3" /> risk: {result.quality.hallucination_risk}
                  </Badge>
                )}
                {result.ingested_chunks > 0 && (
                  <Badge variant="outline" className="gap-1">
                    <Database className="h-3 w-3" /> {result.ingested_chunks} chunk(s) indexed
                  </Badge>
                )}
              </div>
            </CardHeader>
            <CardContent>
              <div className="prose-chat text-sm">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>{result.summary}</ReactMarkdown>
              </div>
              <AgentTrace trace={result.trace} />
              <p className="mt-4 text-sm text-muted-foreground">
                💬 This transcript is now in the knowledge base — head to the{" "}
                <a href="/chat" className="font-medium text-primary underline">Tutor</a>{" "}
                to ask questions about it.
              </p>
            </CardContent>
          </Card>
        </motion.div>
      )}
    </div>
  );
}
