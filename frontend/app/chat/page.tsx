import { Navbar } from "@/components/navbar";
import { OrbBackground } from "@/components/orb-background";
import { ChatInterface } from "@/components/chat-interface";

export default function ChatPage() {
  return (
    <div className="flex h-screen flex-col">
      <OrbBackground />
      <Navbar />
      <ChatInterface />
    </div>
  );
}
