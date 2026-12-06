"use client";

import * as React from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  Activity,
  Bot,
  Cpu,
  Database,
  Languages,
  Layers,
  PlayCircle,
  Youtube,
} from "lucide-react";
import { Navbar } from "@/components/navbar";
import { OrbBackground } from "@/components/orb-background";
import { TiltCard } from "@/components/tilt-card";
import { api, type AgentInfo, type Language, type VideoSummary } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export default function DashboardPage() {
  const [agents, setAgents] = React.useState<AgentInfo[]>([]);
  const [info, setInfo] = React.useState<Record<string, any> | null>(null);
  const [languages, setLanguages] = React.useState<Language[]>([]);
  const [videos, setVideos] = React.useState<VideoSummary[]>([]);

  React.useEffect(() => {
    api.agents().then(setAgents).catch(() => {});
    api.info().then(setInfo).catch(() => {});
    api.languages().then(setLanguages).catch(() => {});
    api.history().then(setVideos).catch(() => {});
  }, []);

  return (
    <div className="flex min-h-screen flex-col">
      <OrbBackground />
      <Navbar />
      <main className="container flex-1 py-10">
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}>
          <Badge variant="outline" className="mb-3">
            <span className="mr-1.5 inline-flex h-1.5 w-1.5 rounded-full bg-emerald-500" />
            Live system
          </Badge>
          <h1 className="text-3xl font-bold tracking-tight md:text-4xl">
            Learning <span className="gradient-text">Dashboard</span>
          </h1>
          <p className="mt-2 max-w-2xl text-muted-foreground">
            A real-time view of the agent ecosystem, the knowledge base the Tutor
            answers from, and every supported language.
          </p>
        </motion.div>

        {/* stat cards */}
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Stat icon={Bot} label="Active agents" value={agents.length || "—"} accent="from-primary/15 to-sky-400/10" />
          <Stat icon={Activity} label="Orchestrator" value={info?.orchestrator ?? "—"} accent="from-emerald-500/15 to-teal-400/10" />
          <Stat icon={Database} label="Videos in knowledge" value={videos.length || info?.documents_indexed || "—"} accent="from-indigo-500/15 to-blue-400/10" />
          <Stat icon={Languages} label="Languages" value={languages.length || "—"} accent="from-blue-500/15 to-cyan-400/10" />
        </div>

        {/* two-column: system config + knowledge base */}
        <div className="mt-6 grid gap-4 lg:grid-cols-5">
          {/* system config */}
          {info && (
            <Card className="lg:col-span-2">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Cpu className="h-5 w-5 text-primary" /> System configuration
                </CardTitle>
              </CardHeader>
              <CardContent className="grid gap-y-1 text-sm">
                <Row k="LLM provider" v={info.llm_provider} />
                <Row k="LLM model" v={info.llm_model} />
                <Row k="Embeddings" v={info.embeddings_provider} />
                <Row k="Vector backend" v={info.vector_backend} />
                <Row k="Whisper" v={info.whisper_enabled ? "enabled" : "disabled"} good={info.whisper_enabled} />
                <Row k="Web research" v={info.web_research_enabled ? "enabled" : "disabled"} good={info.web_research_enabled} />
              </CardContent>
            </Card>
          )}

          {/* knowledge base — summarized videos the Tutor answers from */}
          <Card className={info ? "lg:col-span-3" : "lg:col-span-5"}>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Youtube className="h-5 w-5 text-red-500" /> Knowledge base
                <Badge variant="secondary" className="ml-auto font-normal">
                  {videos.length} video{videos.length === 1 ? "" : "s"}
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent>
              {videos.length === 0 ? (
                <div className="rounded-xl border border-dashed border-border/70 p-6 text-center text-sm text-muted-foreground">
                  <Youtube className="mx-auto mb-2 h-6 w-6 opacity-60" />
                  No videos summarized yet. Summarize one so the Tutor can answer
                  questions from it.
                  <div className="mt-3">
                    <Link href="/summarize" className="inline-flex items-center gap-1.5 font-medium text-primary hover:underline">
                      <PlayCircle className="h-4 w-4" /> Summarize a video
                    </Link>
                  </div>
                </div>
              ) : (
                <div className="space-y-3">
                  {videos.slice(0, 5).map((v, i) => (
                    <motion.div
                      key={v.id}
                      initial={{ opacity: 0, y: 8 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.05 }}
                      className="group flex gap-3 rounded-xl border border-border/70 bg-background/50 p-3 transition-colors hover:border-primary/40"
                    >
                      <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-red-500/10 text-red-500">
                        <Youtube className="h-4 w-4" />
                      </div>
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-sm font-medium">{v.title || v.video_id || "Summarized video"}</p>
                        <p className="mt-0.5 line-clamp-2 text-xs text-muted-foreground">
                          {v.summary?.replace(/[#*`>]/g, "").slice(0, 140)}…
                        </p>
                      </div>
                      <Badge variant="outline" className="h-fit shrink-0 uppercase">{v.language}</Badge>
                    </motion.div>
                  ))}
                  <Link href="/chat" className="inline-flex items-center gap-1.5 text-sm font-medium text-primary hover:underline">
                    Ask the Tutor about these →
                  </Link>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* agents */}
        <div className="mt-10 flex items-center gap-2">
          <Layers className="h-5 w-5 text-primary" />
          <h2 className="text-xl font-semibold">Agent ecosystem</h2>
        </div>
        <div className="mt-4 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {agents.map((a, i) => (
            <motion.div key={a.name}
              initial={{ opacity: 0, y: 12 }} whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }} transition={{ delay: i * 0.04, duration: 0.3 }}>
              <TiltCard intensity={6} className="h-full">
                <div className="flex h-full flex-col p-6">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2.5">
                      <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/10 text-xs font-bold text-primary">
                        {String(i + 1).padStart(2, "0")}
                      </div>
                      <h3 className="text-base font-semibold">{a.role}</h3>
                    </div>
                    <Badge variant="secondary" className="capitalize">{a.name}</Badge>
                  </div>
                  <p className="mt-3 text-sm leading-relaxed text-muted-foreground">{a.persona}</p>
                </div>
              </TiltCard>
            </motion.div>
          ))}
          {agents.length === 0 && (
            <p className="text-muted-foreground">
              Start the backend on port 8000 to load the agent roster.
            </p>
          )}
        </div>

        {/* languages */}
        <div className="mt-10 flex items-center gap-2">
          <Languages className="h-5 w-5 text-primary" />
          <h2 className="text-xl font-semibold">Supported languages</h2>
        </div>
        <div className="mt-4 flex flex-wrap gap-2">
          {languages.map((l) => (
            <span
              key={l.code}
              className="inline-flex items-center gap-2 rounded-full border border-border bg-card/60 px-3.5 py-1.5 text-sm transition-colors hover:border-primary/40"
            >
              <span className="font-medium">{l.native}</span>
              <span className="text-muted-foreground">{l.name}</span>
            </span>
          ))}
        </div>
      </main>
    </div>
  );
}

function Stat({
  icon: Icon, label, value, accent,
}: { icon: any; label: string; value: React.ReactNode; accent: string }) {
  return (
    <Card className="card-hover overflow-hidden">
      <CardContent className="relative flex items-center gap-3 pt-6">
        <div aria-hidden className="absolute -right-6 -top-6 h-20 w-20 rounded-full bg-primary/10 blur-2xl" />
        <div className={`flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br ${accent} text-primary ring-1 ring-primary/15`}>
          <Icon className="h-6 w-6" />
        </div>
        <div>
          <p className="text-2xl font-bold capitalize">{value}</p>
          <p className="text-xs text-muted-foreground">{label}</p>
        </div>
      </CardContent>
    </Card>
  );
}

function Row({ k, v, good }: { k: string; v: React.ReactNode; good?: boolean }) {
  return (
    <div className="flex items-center justify-between border-b border-border/60 py-2 last:border-0">
      <span className="text-muted-foreground">{k}</span>
      <span className={`font-medium capitalize ${good === true ? "text-emerald-600 dark:text-emerald-400" : good === false ? "text-muted-foreground" : ""}`}>
        {v}
      </span>
    </div>
  );
}
