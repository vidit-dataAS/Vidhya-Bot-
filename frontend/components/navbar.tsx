"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";
import { GraduationCap, LayoutDashboard, MessagesSquare, Youtube } from "lucide-react";
import { ThemeToggle } from "@/components/theme-toggle";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

const LINKS = [
  { href: "/chat", label: "Tutor", icon: MessagesSquare },
  { href: "/summarize", label: "Summarize", icon: Youtube },
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
];

export function Navbar() {
  const pathname = usePathname();
  return (
    <header className="sticky top-0 z-40 w-full border-b border-border/50 bg-background/60 backdrop-blur-xl">
      <div className="container flex h-16 items-center justify-between">
        <Link href="/" className="group flex items-center gap-2.5" aria-label="Vidhya Bot home">
          <div className="relative flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-sky-400 via-primary to-blue-700 text-white shadow-[0_4px_20px_-4px_hsl(var(--primary)/0.7)] transition-transform duration-300 group-hover:scale-110 group-hover:rotate-6">
            <GraduationCap className="h-5 w-5" />
            <span className="absolute inset-0 rounded-xl bg-primary/40 blur-md -z-10 opacity-0 transition-opacity group-hover:opacity-100" />
          </div>
          <span className="text-lg font-bold tracking-tight">
            Vidhya<span className="gradient-text">Bot</span>
          </span>
        </Link>

        <nav className="flex items-center gap-0.5 rounded-full border border-border/60 bg-card/40 p-1 backdrop-blur-md sm:gap-1" aria-label="Main navigation">
          {LINKS.map(({ href, label, icon: Icon }) => {
            const active = pathname === href;
            return (
              <Link
                key={href}
                href={href}
                className={cn(
                  "relative flex items-center gap-1.5 rounded-full px-3 py-1.5 text-sm font-medium transition-colors sm:px-4",
                  active ? "text-primary-foreground" : "text-muted-foreground hover:text-foreground"
                )}
              >
                {active && (
                  <motion.span
                    layoutId="nav-pill"
                    className="absolute inset-0 -z-10 rounded-full bg-gradient-to-r from-blue-600 to-primary shadow-[0_4px_16px_-4px_hsl(var(--primary)/0.6)]"
                    transition={{ type: "spring", stiffness: 380, damping: 30 }}
                  />
                )}
                <Icon className="h-4 w-4" />
                <span className="hidden sm:inline">{label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="flex items-center gap-1">
          <ThemeToggle />
          <Link href="/chat" className="ml-1 hidden sm:block">
            <Button size="sm" variant="gradient">Start learning</Button>
          </Link>
        </div>
      </div>
    </header>
  );
}
