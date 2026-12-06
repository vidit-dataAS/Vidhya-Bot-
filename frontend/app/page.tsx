"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import {
  ArrowRight,
  Bot,
  Languages,
  Mic,
  Network,
  Search,
  ShieldCheck,
  Sparkles,
  Youtube,
} from "lucide-react";
import { Navbar } from "@/components/navbar";
import { OrbBackground } from "@/components/orb-background";
import { HeroMockup } from "@/components/hero-mockup";
import { TiltCard } from "@/components/tilt-card";
import { CountUp } from "@/components/count-up";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

const AGENTS = [
  "Intent", "Planner", "Research", "Retrieval", "Teacher",
  "Content", "Assessment", "Curriculum", "Quality", "Translation",
];

const STATS = [
  { to: 10, suffix: "+", label: "Autonomous agents" },
  { to: 14, suffix: "", label: "Indian languages" },
  { to: 100, suffix: "%", label: "Answers quality-checked" },
];

// Bento feature grid — the first two tiles span wide for rhythm.
const FEATURES = [
  { icon: Network, title: "Multi-Agent System", desc: "Teacher, Research, Content, Assessment, Curriculum, Quality & Translation agents collaborate on every answer.", span: "lg:col-span-2" },
  { icon: Search, title: "RAG Knowledge", desc: "Retrieval-augmented generation grounds answers in real documents and semantic search.", span: "" },
  { icon: Languages, title: "14 Languages", desc: "Hindi, Tamil, Bengali, Gujarati, Marathi & more — with automatic language detection.", span: "" },
  { icon: Mic, title: "Voice Tutoring", desc: "Whisper-powered speech-to-text for hands-free, multilingual learning.", span: "" },
  { icon: Youtube, title: "YouTube Summaries", desc: "Paste any video link — get a transcript-grounded summary in your language, indexed for follow-up questions.", span: "" },
  { icon: ShieldCheck, title: "Quality Checks", desc: "A dedicated agent reviews each response for hallucinations and consistency.", span: "" },
  { icon: Sparkles, title: "Personalized", desc: "Adapts to your role and level — student, teacher, researcher or professional.", span: "lg:col-span-2" },
];

const STEPS = [
  { n: "01", title: "Ask in any language", desc: "Type or speak your question — the intent agent detects language and goal automatically." },
  { n: "02", title: "Agents collaborate", desc: "Research, retrieval, teaching, assessment and quality agents work the problem together." },
  { n: "03", title: "Learn, verified", desc: "You get a grounded, quality-checked answer in your language — with quizzes and sources." },
];

export default function Home() {
  return (
    <div className="relative flex min-h-screen flex-col overflow-x-clip">
      <OrbBackground />
      <Navbar />
      <main className="flex-1">
        {/* Hero */}
        <section className="container pb-6 pt-14 text-center md:pt-20">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            <div className="mb-5 flex justify-center">
              <span className="inline-flex items-center gap-2 rounded-full border border-primary/25 bg-primary/5 px-4 py-1.5 text-xs font-medium backdrop-blur">
                <span className="relative flex h-2 w-2">
                  <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-primary opacity-75" />
                  <span className="relative inline-flex h-2 w-2 rounded-full bg-primary" />
                </span>
                Agentic AI · RAG · Multilingual
              </span>
            </div>
            <h1 className="mx-auto max-w-4xl text-balance text-4xl font-extrabold leading-[1.03] tracking-tight md:text-6xl lg:text-7xl">
              Your multilingual <span className="gradient-text">AI tutor</span>,
              powered by a team of agents
            </h1>
            <p className="mx-auto mt-6 max-w-2xl text-lg leading-relaxed text-muted-foreground">
              Vidhya Bot doesn&apos;t just answer — autonomous agents research, teach,
              assess, verify and translate together to deliver accurate,
              personalized learning in 14 Indian languages.
            </p>
            <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
              <Link href="/chat">
                <Button size="xl" variant="gradient">
                  <Bot className="h-5 w-5" /> Start learning free
                </Button>
              </Link>
              <Link href="/dashboard">
                <Button size="xl" variant="outline">
                  View dashboard <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
            </div>
          </motion.div>

          {/* Product mockup — a coded analytics-dashboard screenshot */}
          <div className="mt-10">
            <HeroMockup />
          </div>
        </section>

        {/* Agent pipeline marquee */}
        <section className="relative py-6" aria-label="Agent pipeline">
          <div className="pointer-events-none absolute inset-y-0 left-0 z-10 w-24 bg-gradient-to-r from-background to-transparent" />
          <div className="pointer-events-none absolute inset-y-0 right-0 z-10 w-24 bg-gradient-to-l from-background to-transparent" />
          <div className="flex overflow-hidden">
            <div className="flex shrink-0 animate-marquee items-center gap-3 pr-3 motion-reduce:animate-none">
              {[...AGENTS, ...AGENTS].map((a, i) => (
                <span key={i} className="flex items-center gap-3">
                  <span className="rounded-full border border-border/70 bg-card/50 px-4 py-1.5 text-sm font-medium backdrop-blur">
                    {a}
                  </span>
                  <span className="text-primary/50" aria-hidden>→</span>
                </span>
              ))}
            </div>
          </div>
        </section>

        {/* Stats band */}
        <section className="container py-12">
          <div className="mx-auto grid max-w-4xl grid-cols-1 gap-4 sm:grid-cols-3">
            {STATS.map((s, i) => (
              <motion.div
                key={s.label}
                initial={{ opacity: 0, y: 14 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.06, duration: 0.35 }}
                className="glass card-hover rounded-2xl p-7 text-center"
              >
                <p className="gradient-text text-4xl font-extrabold md:text-5xl">
                  <CountUp to={s.to} suffix={s.suffix} />
                </p>
                <p className="mt-2 text-sm text-muted-foreground">{s.label}</p>
              </motion.div>
            ))}
          </div>
        </section>

        {/* Features — bento */}
        <section className="container pb-20 pt-4">
          <motion.div
            initial={{ opacity: 0, y: 14 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="mx-auto mb-12 max-w-2xl text-center"
          >
            <Badge variant="outline" className="mb-4">Capabilities</Badge>
            <h2 className="text-3xl font-bold tracking-tight md:text-4xl">
              Everything a great tutor does — <span className="gradient-text">automated</span>
            </h2>
          </motion.div>
          <div className="grid auto-rows-fr gap-5 md:grid-cols-2 lg:grid-cols-3">
            {FEATURES.map((f, i) => (
              <motion.div
                key={f.title}
                initial={{ opacity: 0, y: 16 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: (i % 3) * 0.05, duration: 0.35 }}
                className={f.span}
              >
                <TiltCard className="h-full">
                  <div className="flex h-full flex-col p-6">
                    <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-primary/15 to-sky-400/10 text-primary ring-1 ring-primary/15">
                      <f.icon className="h-6 w-6" />
                    </div>
                    <h3 className="mb-1.5 text-lg font-semibold">{f.title}</h3>
                    <p className="text-sm leading-relaxed text-muted-foreground">{f.desc}</p>
                  </div>
                </TiltCard>
              </motion.div>
            ))}
          </div>
        </section>

        {/* How it works */}
        <section className="container pb-20">
          <motion.h2
            initial={{ opacity: 0, y: 14 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="mb-12 text-center text-3xl font-bold tracking-tight md:text-4xl"
          >
            How it <span className="gradient-text">works</span>
          </motion.h2>
          <div className="relative mx-auto grid max-w-5xl gap-5 md:grid-cols-3">
            {/* connecting line */}
            <div className="pointer-events-none absolute left-0 right-0 top-10 hidden h-px bg-gradient-to-r from-transparent via-primary/30 to-transparent md:block" />
            {STEPS.map((s, i) => (
              <motion.div
                key={s.n}
                initial={{ opacity: 0, y: 16 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.08, duration: 0.35 }}
                className="glass relative rounded-2xl p-6"
              >
                <div className="mb-4 inline-flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-primary to-blue-700 text-sm font-bold text-white shadow-[0_8px_24px_-8px_hsl(var(--primary)/0.6)]">
                  {s.n}
                </div>
                <h3 className="mb-1.5 text-lg font-semibold">{s.title}</h3>
                <p className="text-sm leading-relaxed text-muted-foreground">{s.desc}</p>
              </motion.div>
            ))}
          </div>
        </section>

        {/* Final CTA */}
        <section className="container pb-24">
          <motion.div
            initial={{ opacity: 0, y: 18 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="relative overflow-hidden rounded-3xl bg-navy p-10 text-center text-navy-foreground shadow-[0_40px_100px_-30px_hsl(214_96%_54%/0.4)] md:p-16"
          >
            {/* subtle grid + accent inside the navy panel */}
            <div
              aria-hidden
              className="absolute inset-0 opacity-[0.18]"
              style={{
                backgroundImage:
                  "linear-gradient(rgba(255,255,255,0.5) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.5) 1px, transparent 1px)",
                backgroundSize: "40px 40px",
                maskImage: "radial-gradient(ellipse 60% 80% at 50% 0%, black, transparent 70%)",
                WebkitMaskImage: "radial-gradient(ellipse 60% 80% at 50% 0%, black, transparent 70%)",
              }}
            />
            <div aria-hidden className="absolute -top-24 left-1/2 h-56 w-[30rem] -translate-x-1/2 rounded-full bg-primary/40 blur-[100px]" />
            <h2 className="relative text-3xl font-bold tracking-tight md:text-4xl">
              Ready to learn in <span className="text-sky-300">your language</span>?
            </h2>
            <p className="relative mx-auto mt-3 max-w-xl text-white/70">
              Ask a question, generate a quiz, or summarise a lecture video —
              the agent team is standing by.
            </p>
            <Link href="/chat" className="relative mt-8 inline-block">
              <Button size="xl" variant="gradient">
                <Bot className="h-5 w-5" /> Open the Tutor
              </Button>
            </Link>
          </motion.div>
        </section>
      </main>

      <footer className="border-t border-border/60 py-8">
        <div className="container text-center text-sm text-muted-foreground">
          Vidhya Bot — Multilingual Agentic AI Tutor · Built with FastAPI, LangGraph &amp; Next.js
        </div>
      </footer>
    </div>
  );
}
