"""Video Summary Agent — turns a YouTube transcript into study notes.

Handles long transcripts with a map-reduce strategy: summarise each chunk, then
synthesise a final summary from the chunk summaries (bounded to keep cost sane).
"""
from __future__ import annotations

from ..graph.state import GraphState
from ..rag.pipeline import chunk_text
from .base import Agent, AgentResult

_MAX_CHUNKS = 5  # cap map-reduce fan-out (long videos only)
# Transcripts up to this many words are summarised in a SINGLE LLM call (fits the
# Ollama context window), instead of the much slower map-reduce fan-out. Covers
# most sub-~20-minute videos — one call rather than 4-6.
_SINGLE_PASS_WORDS = 2600


class YouTubeSummaryAgent(Agent):
    name = "youtube"
    role = "Video Summary Agent"
    persona = (
        "You are an expert at summarising educational YouTube video transcripts "
        "into clear, structured study notes. The text you receive is a video "
        "transcript (it may be noisy or lack punctuation). Produce clean Markdown."
    )

    def run(self, state: GraphState) -> AgentResult:
        transcript = state.research_notes or ""
        title = state.video_title or "this video"
        if not transcript.strip():
            state.answer = "No transcript text was provided to summarise."
            state.log(self.name, state.answer)
            return AgentResult(self.name, state.answer)

        word_count = len(transcript.split())
        if word_count <= _SINGLE_PASS_WORDS:
            # Fast path: one LLM call for the whole transcript.
            summary = self._summarise_single(transcript, title, state.level)
            n_chunks = 1
        else:
            chunks = chunk_text(transcript, size=900, overlap=60)
            summary = self._map_reduce(chunks, title, state.level)
            n_chunks = len(chunks)

        state.answer = summary
        state.log(self.name, summary, chunks=n_chunks,
                  transcript_chars=len(transcript))
        return AgentResult(self.name, summary, {"chunks": n_chunks})

    # -- helpers ----------------------------------------------------------
    def _summarise_single(self, text: str, title: str, level: str) -> str:
        prompt = (
            f"Summarise the following YouTube video transcript for a {level} learner.\n"
            f"Video title: {title}\n\n"
            f"Transcript:\n{text}\n\n"
            f"Produce well-structured Markdown with:\n"
            f"## Overview (2-3 sentences)\n"
            f"## Key points (bullet list)\n"
            f"## Key terms (term — definition)\n"
            f"## Takeaways (what to remember)"
        )
        return self.think(prompt, max_tokens=900)

    def _map_reduce(self, chunks: list[str], title: str, level: str) -> str:
        selected = chunks[:_MAX_CHUNKS]
        partials = []
        for i, ch in enumerate(selected, 1):
            p = self.think(
                f"This is part {i}/{len(selected)} of a video transcript titled "
                f"'{title}'. Summarise the main ideas of THIS part in 3-5 bullets.\n\n{ch}",
                max_tokens=300,
            )
            partials.append(f"Part {i}:\n{p}")
        combined = "\n\n".join(partials)
        note = ""
        if len(chunks) > _MAX_CHUNKS:
            note = (f"\n\n(Note: summarised the first {_MAX_CHUNKS} of {len(chunks)} "
                    f"segments for length.)")
        final = self.think(
            f"Below are partial summaries of a video titled '{title}'. Synthesise "
            f"them into one clean summary for a {level} learner with sections: "
            f"## Overview, ## Key points, ## Key terms, ## Takeaways.\n\n{combined}",
            max_tokens=900,
        )
        return final + note
