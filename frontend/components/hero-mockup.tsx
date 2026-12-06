"use client";

import { motion } from "framer-motion";
import {
  BadgeCheck,
  Bot,
  Languages,
  ShieldCheck,
  Sparkles,
  TrendingUp,
} from "lucide-react";

// A coded "product screenshot" — a mini analytics dashboard inside a browser
// frame. Crisp, responsive and theme-aware (reads as a real product, not an
// AI-generated image). Replaces the WebGL hero.

const BARS = [42, 68, 55, 80, 62, 91, 74];
const KPIS = [
  { icon: Bot, label: "Answers today", value: "1,284", trend: "+12%" },
  { icon: Languages, label: "Languages", value: "14", trend: "live" },
  { icon: ShieldCheck, label: "Quality score", value: "98%", trend: "+3%" },
];
const PIPELINE = ["Intent", "Research", "Retrieval", "Teacher", "Quality"];

export function HeroMockup({ className }: { className?: string }) {
  return (
    <div className={"relative mx-auto w-full max-w-4xl " + (className ?? "")}>
      {/* soft blue glow under the mockup */}
      <div className="pointer-events-none absolute -inset-x-10 -bottom-8 top-10 rounded-[2rem] bg-primary/15 blur-[70px]" />

      <motion.div
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, ease: [0.22, 1, 0.36, 1] }}
        className="relative overflow-hidden rounded-2xl border border-border bg-card shadow-[0_40px_100px_-30px_hsl(214_96%_54%/0.35)]"
      >
        {/* browser chrome */}
        <div className="flex items-center gap-2 border-b border-border/70 bg-muted/50 px-4 py-3">
          <span className="h-3 w-3 rounded-full bg-red-400/80" />
          <span className="h-3 w-3 rounded-full bg-amber-400/80" />
          <span className="h-3 w-3 rounded-full bg-emerald-400/80" />
          <div className="mx-auto flex items-center gap-2 rounded-md border border-border bg-background/70 px-3 py-1 text-xs text-muted-foreground">
            <span className="h-2 w-2 rounded-full bg-emerald-500" />
            app.vidhyabot.ai/dashboard
          </div>
        </div>

        {/* dashboard body */}
        <div className="grid gap-4 p-4 sm:p-6 lg:grid-cols-5">
          {/* chart card */}
          <div className="rounded-xl border border-border bg-background/60 p-4 lg:col-span-3">
            <div className="mb-4 flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold">Learning activity</p>
                <p className="text-xs text-muted-foreground">Last 7 days</p>
              </div>
              <span className="inline-flex items-center gap-1 rounded-full bg-primary/10 px-2 py-1 text-xs font-medium text-primary">
                <TrendingUp className="h-3 w-3" /> +18%
              </span>
            </div>
            <div className="flex h-36 items-end justify-between gap-2">
              {BARS.map((h, i) => (
                <motion.div
                  key={i}
                  initial={{ height: 0 }}
                  animate={{ height: `${h}%` }}
                  transition={{ delay: 0.4 + i * 0.08, duration: 0.7, ease: [0.22, 1, 0.36, 1] }}
                  className="w-full rounded-t-md bg-gradient-to-t from-primary/40 to-primary"
                />
              ))}
            </div>
            <div className="mt-2 flex justify-between text-[10px] text-muted-foreground">
              {["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].map((d) => (
                <span key={d}>{d}</span>
              ))}
            </div>
          </div>

          {/* KPI column */}
          <div className="grid gap-3 lg:col-span-2">
            {KPIS.map((k, i) => (
              <motion.div
                key={k.label}
                initial={{ opacity: 0, x: 16 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.5 + i * 0.1, duration: 0.4 }}
                className="flex items-center gap-3 rounded-xl border border-border bg-background/60 p-3"
              >
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10 text-primary">
                  <k.icon className="h-5 w-5" />
                </div>
                <div className="min-w-0">
                  <p className="text-lg font-bold leading-none">{k.value}</p>
                  <p className="truncate text-xs text-muted-foreground">{k.label}</p>
                </div>
                <span className="ml-auto rounded-full bg-emerald-500/10 px-2 py-0.5 text-[10px] font-medium text-emerald-600 dark:text-emerald-400">
                  {k.trend}
                </span>
              </motion.div>
            ))}
          </div>

          {/* agent pipeline strip */}
          <div className="rounded-xl border border-border bg-background/60 p-4 lg:col-span-5">
            <div className="mb-3 flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-primary" />
              <p className="text-sm font-semibold">Agent workflow</p>
              <span className="ml-auto text-xs text-muted-foreground">completed in 1.2s</span>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              {PIPELINE.map((p, i) => (
                <motion.div
                  key={p}
                  initial={{ opacity: 0, scale: 0.9 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ delay: 0.8 + i * 0.12, duration: 0.3 }}
                  className="flex items-center gap-2"
                >
                  <span className="inline-flex items-center gap-1.5 rounded-full border border-border bg-card px-3 py-1.5 text-xs font-medium">
                    <BadgeCheck className="h-3.5 w-3.5 text-emerald-500" />
                    {p}
                  </span>
                  {i < PIPELINE.length - 1 && (
                    <span className="text-primary/40" aria-hidden>→</span>
                  )}
                </motion.div>
              ))}
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
}
