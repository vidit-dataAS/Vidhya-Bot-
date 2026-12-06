"use client";

// Clean, corporate ambient background: a crisp white (or deep-navy in dark
// mode) canvas with a faint blueprint grid and a couple of very soft blue
// accent glows near the top. Deliberately restrained — no heavy gradient
// blobs — so the UI reads as a polished product, not an "AI landing page".
export function OrbBackground() {
  return (
    <div aria-hidden className="pointer-events-none fixed inset-0 -z-10 overflow-hidden bg-background">
      {/* fine blueprint grid, faded toward the edges */}
      <div
        className="absolute inset-0 opacity-[0.5] dark:opacity-[0.25]"
        style={{
          backgroundImage:
            "linear-gradient(hsl(var(--foreground) / 0.05) 1px, transparent 1px), linear-gradient(90deg, hsl(var(--foreground) / 0.05) 1px, transparent 1px)",
          backgroundSize: "48px 48px",
          maskImage:
            "radial-gradient(ellipse 80% 60% at 50% 0%, black 30%, transparent 80%)",
          WebkitMaskImage:
            "radial-gradient(ellipse 80% 60% at 50% 0%, black 30%, transparent 80%)",
        }}
      />

      {/* soft blue accent, top-center */}
      <div className="absolute left-1/2 top-[-18rem] h-[34rem] w-[52rem] -translate-x-1/2 rounded-full bg-primary/10 blur-[120px] dark:bg-primary/15" />
      {/* faint secondary accent, upper right */}
      <div className="absolute right-[-8rem] top-[6rem] h-[26rem] w-[26rem] rounded-full bg-[hsl(var(--brand-3))]/8 blur-[110px] dark:bg-[hsl(var(--brand-3))]/12" />
    </div>
  );
}
