"use client";

import * as React from "react";
import {
  motion,
  useMotionValue,
  useSpring,
  useTransform,
  useReducedMotion,
} from "framer-motion";
import { cn } from "@/lib/utils";

// 3D perspective tilt-on-hover card with a moving glare highlight —
// the signature interaction of the "3d website" style. Falls back to a
// static card when prefers-reduced-motion is set.
export function TiltCard({
  children,
  className,
  intensity = 10,
}: {
  children: React.ReactNode;
  className?: string;
  intensity?: number;
}) {
  const reduce = useReducedMotion();
  const ref = React.useRef<HTMLDivElement>(null);
  const mx = useMotionValue(0.5);
  const my = useMotionValue(0.5);
  const sx = useSpring(mx, { stiffness: 220, damping: 24 });
  const sy = useSpring(my, { stiffness: 220, damping: 24 });
  const rotateX = useTransform(sy, [0, 1], [intensity, -intensity]);
  const rotateY = useTransform(sx, [0, 1], [-intensity, intensity]);
  const glareX = useTransform(sx, [0, 1], ["20%", "80%"]);
  const glareY = useTransform(sy, [0, 1], ["20%", "80%"]);

  function onMouseMove(e: React.MouseEvent) {
    if (reduce || !ref.current) return;
    const rect = ref.current.getBoundingClientRect();
    mx.set((e.clientX - rect.left) / rect.width);
    my.set((e.clientY - rect.top) / rect.height);
  }
  function onMouseLeave() {
    mx.set(0.5);
    my.set(0.5);
  }

  return (
    <div style={{ perspective: 900 }} className="h-full">
      <motion.div
        ref={ref}
        onMouseMove={onMouseMove}
        onMouseLeave={onMouseLeave}
        style={reduce ? undefined : { rotateX, rotateY, transformStyle: "preserve-3d" }}
        className={cn(
          "group relative h-full rounded-xl border border-border bg-card/80 backdrop-blur-sm transition-shadow duration-300 hover:shadow-[0_20px_50px_-16px_hsl(var(--primary)/0.35)]",
          className
        )}
      >
        {/* glare */}
        {!reduce && (
          <motion.div
            aria-hidden
            className="pointer-events-none absolute inset-0 rounded-xl opacity-0 transition-opacity duration-300 group-hover:opacity-100"
            style={{
              background: `radial-gradient(320px circle at ${"var(--gx)"} ${"var(--gy)"}, hsl(var(--primary) / 0.12), transparent 65%)`,
              // @ts-ignore custom properties driven by motion values
              "--gx": glareX,
              "--gy": glareY,
            }}
          />
        )}
        <div style={{ transform: "translateZ(24px)" }} className="h-full">
          {children}
        </div>
      </motion.div>
    </div>
  );
}
