import { Navbar } from "@/components/navbar";
import { OrbBackground } from "@/components/orb-background";
import { YouTubeSummarizer } from "@/components/youtube-summarizer";

export default function SummarizePage() {
  return (
    <div className="flex min-h-screen flex-col">
      <OrbBackground />
      <Navbar />
      <main className="flex-1">
        <YouTubeSummarizer />
      </main>
    </div>
  );
}
