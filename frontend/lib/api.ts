// Thin API client for the Vidhya Bot backend.
//
// By default calls go to /api/v1/*, which next.config.mjs proxies to FastAPI
// (same-origin — good for the Docker/standalone build). But the Next.js dev
// proxy drops long-running connections ("socket hang up" / ECONNRESET), which
// breaks slow endpoints like /youtube/summarize and /chat on a local LLM.
// Set NEXT_PUBLIC_API_BASE_URL (e.g. http://localhost:8000/api/v1) to call the
// backend DIRECTLY and bypass the proxy entirely (backend CORS allows :3000).
const BASE = (process.env.NEXT_PUBLIC_API_BASE_URL || "/api/v1").replace(/\/+$/, "");

export interface ChatRequest {
  query: string;
  language?: string;
  role?: string;
  level?: string;
  auto_detect_language?: boolean;
}

export interface TraceStep {
  agent: string;
  summary: string;
  [k: string]: unknown;
}

export interface ChatResponse {
  response: string;
  intent: string;
  detected_language: string;
  language: string;
  quiz: Record<string, any>;
  quality: Record<string, any>;
  sources: Array<Record<string, any>>;
  trace: TraceStep[];
}

export interface Language {
  code: string;
  name: string;
  native: string;
}

export interface YouTubeSummarizeRequest {
  url?: string;
  transcript?: string;
  language?: string;
  level?: string;
  ingest?: boolean;
}

export interface YouTubeSummarizeResponse {
  summary: string;
  title: string | null;
  video_id: string | null;
  language: string;
  transcript_language: string | null;
  transcript_chars: number;
  ingested_chunks: number;
  quality: Record<string, any>;
  trace: TraceStep[];
}

export interface AgentInfo {
  name: string;
  role: string;
  persona: string;
}

export interface VideoSummary {
  id: number;
  video_id: string | null;
  url: string | null;
  title: string | null;
  language: string;
  summary: string;
  created_at: string;
}

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    // surface the backend's error detail (e.g. "no transcript available")
    let detail = `${res.status} ${res.statusText}`;
    try {
      const j = await res.json();
      if (j?.detail) detail = j.detail;
    } catch {}
    throw new Error(detail);
  }
  return res.json();
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}

export interface TranscriptionResponse {
  text: string;
  language: string;
}

async function transcribe(blob: Blob, language?: string): Promise<TranscriptionResponse> {
  const form = new FormData();
  form.append("file", blob, "voice.webm");
  if (language) form.append("language", language);
  const res = await fetch(`${BASE}/speech/transcribe`, { method: "POST", body: form });
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      const j = await res.json();
      if (j?.detail) detail = j.detail;
    } catch {}
    throw new Error(detail);
  }
  return res.json();
}

// Fetch the supported languages from the live API, retrying briefly while the
// backend boots. Throws a real error if the backend stays unreachable —
// callers must surface it, never substitute static data.
async function languages(retries = 4, delayMs = 1500): Promise<Language[]> {
  let lastError: unknown = null;
  for (let attempt = 0; attempt <= retries; attempt++) {
    try {
      const list = await get<Language[]>("/languages");
      if (Array.isArray(list) && list.length) return list;
      lastError = new Error("Language list from the backend was empty.");
    } catch (e) {
      lastError = e;
    }
    if (attempt < retries) {
      await new Promise((r) => setTimeout(r, delayMs));
    }
  }
  throw lastError instanceof Error
    ? lastError
    : new Error("Could not load languages from the backend.");
}

export const api = {
  chat: (req: ChatRequest) => post<ChatResponse>("/chat", req),
  transcribe,
  languages,
  agents: () => get<AgentInfo[]>("/agents"),
  info: () => get<Record<string, any>>("/info"),
  history: () => get<VideoSummary[]>("/youtube/history"),
  ingest: (text: string, source = "user-upload") =>
    post<{ chunks_added: number; total_documents: number }>("/rag/ingest", {
      text,
      source,
    }),
  summarizeYouTube: (req: YouTubeSummarizeRequest) =>
    post<YouTubeSummarizeResponse>("/youtube/summarize", req),
};
