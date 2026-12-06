"use client";

import { motion } from "framer-motion";
import { CheckCircle2 } from "lucide-react";
import type { TraceStep } from "@/lib/api";
import { Badge } from "@/components/ui/badge";

export function AgentTrace({ trace }: { trace: TraceStep[] }) {
  if (!trace?.length) return null;
  return (
    <div className="mt-3 rounded-lg border border-border/70 bg-muted/40 p-3">
      <p className="mb-2 text-xs font-medium uppercase tracking-wide text-muted-foreground">
        Agent workflow
      </p>
      <div className="flex flex-col gap-1.5">
        {trace.map((step, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, x: -8 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.04, duration: 0.25 }}
            className="flex items-start gap-2 text-sm"
          >
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-primary" />
            <div>
              <Badge variant="secondary" className="mr-2 capitalize">
                {step.agent}
              </Badge>
              <span className="text-muted-foreground">{step.summary}</span>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
