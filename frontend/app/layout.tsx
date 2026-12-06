import type { Metadata } from "next";
import { Karla, Sora } from "next/font/google";
import "./globals.css";
import { ThemeProvider } from "@/components/theme-provider";

// Body: Karla (matches the reference site). Headings: Sora — a clean geometric
// sans that stands in for Gilroy for a polished, corporate look.
const karla = Karla({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-karla",
  weight: ["400", "500", "600", "700"],
});
const sora = Sora({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-sora",
  weight: ["500", "600", "700", "800"],
});

export const metadata: Metadata = {
  title: "Vidhya Bot — Agentic AI Tutor",
  description:
    "Multilingual Agentic AI Tutor — multi-agent, RAG-powered, voice-enabled learning in 14 Indian languages.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning className={`${karla.variable} ${sora.variable}`}>
      <body className="min-h-screen font-sans antialiased">
        <ThemeProvider attribute="class" defaultTheme="light" enableSystem>
          {children}
        </ThemeProvider>
      </body>
    </html>
  );
}
