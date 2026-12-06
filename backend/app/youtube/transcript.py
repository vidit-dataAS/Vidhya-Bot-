"""Fetch transcripts (and titles) for YouTube videos.

Uses `youtube-transcript-api` (pure python, no API key). Written defensively to
support both the 0.6.x classmethod API and the 1.x instance API, and to fail
with a clear, user-facing message instead of a stack trace.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import glob
import re
from dataclasses import dataclass
from typing import List, Optional
from urllib.parse import parse_qs, urlparse

import httpx
from loguru import logger

from ..config import settings


class TranscriptError(Exception):
    """Raised when a transcript cannot be fetched."""


@dataclass
class TranscriptResult:
    video_id: str
    text: str
    language: str
    segments: List[dict]

    @property
    def char_count(self) -> int:
        return len(self.text)


_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def extract_video_id(url_or_id: str) -> Optional[str]:
    """Accepts a full YouTube URL or a bare 11-char video id."""
    if not url_or_id:
        return None
    url_or_id = url_or_id.strip()

    # already a bare id
    if _ID_RE.match(url_or_id):
        return url_or_id

    try:
        parsed = urlparse(url_or_id)
    except Exception:
        return None

    host = (parsed.hostname or "").lower().replace("www.", "")

    if host == "youtu.be":
        cand = parsed.path.lstrip("/").split("/")[0]
        return cand if _ID_RE.match(cand) else None

    if host in ("youtube.com", "m.youtube.com", "music.youtube.com"):
        if parsed.path == "/watch":
            cand = parse_qs(parsed.query).get("v", [""])[0]
            return cand if _ID_RE.match(cand) else None
        # /embed/<id>, /shorts/<id>, /live/<id>, /v/<id>
        m = re.match(r"^/(?:embed|shorts|live|v)/([A-Za-z0-9_-]{11})", parsed.path)
        if m:
            return m.group(1)

    # last resort: find an 11-char token in the string
    m = re.search(r"([A-Za-z0-9_-]{11})", url_or_id)
    return m.group(1) if m else None


def fetch_title(url_or_id: str) -> Optional[str]:
    """Best-effort video title via YouTube's public oEmbed endpoint (no key)."""
    vid = extract_video_id(url_or_id)
    if not vid:
        return None
    try:
        r = httpx.get(
            "https://www.youtube.com/oembed",
            params={"url": f"https://www.youtube.com/watch?v={vid}", "format": "json"},
            timeout=10,
        )
        if r.status_code == 200:
            return r.json().get("title")
    except Exception as exc:  # pragma: no cover
        logger.debug(f"oEmbed title fetch failed: {exc}")
    return None


def _fetch_raw(video_id: str, languages: List[str]) -> tuple[list, str]:
    """Return (segments, language_code) handling both library API versions."""
    from youtube_transcript_api import YouTubeTranscriptApi  # type: ignore

    # 0.6.x classmethod API
    if hasattr(YouTubeTranscriptApi, "get_transcript"):
        try:
            segs = YouTubeTranscriptApi.get_transcript(video_id, languages=languages)
            return segs, languages[0]
        except Exception:
            # try any available transcript, translated to the first preference
            listing = YouTubeTranscriptApi.list_transcripts(video_id)
            for tr in listing:
                try:
                    return tr.fetch(), tr.language_code
                except Exception:
                    continue
            raise

    # 1.x instance API
    api = YouTubeTranscriptApi()
    fetched = api.fetch(video_id, languages=languages)
    segs = [
        {"text": s.text, "start": s.start, "duration": s.duration}
        for s in fetched
    ]
    return segs, getattr(fetched, "language_code", languages[0])


def _parse_json3(path: str) -> list:
    """Parse a yt-dlp json3 subtitle file into [{text,start,duration}] segments."""
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    segments: list = []
    for ev in data.get("events", []):
        parts = [s.get("utf8", "") for s in ev.get("segs", []) if s.get("utf8")]
        text = "".join(parts).strip()
        if not text:
            continue
        start = ev.get("tStartMs", 0) / 1000.0
        dur = ev.get("dDurationMs", 0) / 1000.0
        segments.append({"text": text, "start": start, "duration": dur})
    return segments


def _fetch_via_ytdlp(video_id: str, languages: List[str]) -> tuple[list, str]:
    """Fallback that shells out to yt-dlp — robust against the 429/IpBlocked that
    hits youtube-transcript-api's direct timedtext requests. Uses cookies when
    configured so YouTube treats the request as an authenticated user."""
    url = f"https://www.youtube.com/watch?v={video_id}"
    sub_langs = ",".join(languages) if languages else "en"

    with tempfile.TemporaryDirectory() as tmp:
        out_tmpl = os.path.join(tmp, "%(id)s.%(ext)s")
        cmd = [
            sys.executable, "-m", "yt_dlp",
            "--no-update", "--skip-download", "--quiet", "--no-warnings",
            "--write-subs", "--write-auto-subs",
            "--sub-langs", sub_langs,
            "--sub-format", "json3",
            "-o", out_tmpl, url,
        ]
        if settings.yt_cookies_file and os.path.exists(settings.yt_cookies_file):
            cmd[4:4] = ["--cookies", settings.yt_cookies_file]
            logger.debug(f"[ytdlp] using cookies file {settings.yt_cookies_file}")
        elif settings.yt_cookies_from_browser:
            cmd[4:4] = ["--cookies-from-browser", settings.yt_cookies_from_browser]
            logger.debug(f"[ytdlp] using cookies from {settings.yt_cookies_from_browser}")

        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        except FileNotFoundError as exc:
            raise TranscriptError(
                "yt-dlp is not installed in the backend venv. Run "
                "`pip install -r requirements.txt`."
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise TranscriptError("yt-dlp timed out fetching the transcript.") from exc

        files = sorted(glob.glob(os.path.join(tmp, "*.json3")))
        if not files:
            err = (proc.stderr or proc.stdout or "").strip()
            hint = ""
            low = err.lower()
            if "429" in low or "too many requests" in low or "sign in" in low or "bot" in low:
                hint = (
                    " YouTube is still blocking this request. Add your YouTube "
                    "login cookies (set YT_COOKIES_FILE in backend/.env to an "
                    "exported cookies.txt) and try again."
                )
            raise TranscriptError(
                f"yt-dlp could not retrieve captions for this video.{hint} "
                f"({err[-300:]})"
            )

        # Prefer a file whose language code matches a preference exactly.
        chosen = files[0]
        for lang in languages:
            for f in files:
                if f.endswith(f".{lang}.json3"):
                    chosen = f
                    break
            else:
                continue
            break

        lang_code = os.path.basename(chosen).split(".")[-2]
        segments = _parse_json3(chosen)
        if not segments:
            raise TranscriptError("yt-dlp returned an empty transcript.")
        return segments, lang_code


def fetch_transcript(
    url_or_id: str, languages: Optional[List[str]] = None
) -> TranscriptResult:
    """Fetch and flatten a transcript. Raises TranscriptError on failure.

    Tries youtube-transcript-api first (fast, no deps); on ANY failure — most
    commonly YouTube IP-blocking the direct request (429) — falls back to yt-dlp.
    """
    video_id = extract_video_id(url_or_id)
    if not video_id:
        raise TranscriptError(
            "Could not parse a YouTube video id from the input. "
            "Paste a full video URL or an 11-character id."
        )

    prefs = languages or ["en", "hi", "en-US", "en-GB"]
    primary_err: Optional[str] = None
    try:
        segments, lang = _fetch_raw(video_id, prefs)
    except ImportError as exc:  # pragma: no cover
        raise TranscriptError(
            "youtube-transcript-api is not installed. Run "
            "`pip install -r requirements.txt`."
        ) from exc
    except Exception as exc:
        primary_err = str(exc) or exc.__class__.__name__
        logger.warning(
            f"youtube-transcript-api failed ({exc.__class__.__name__}); "
            f"falling back to yt-dlp."
        )
        try:
            segments, lang = _fetch_via_ytdlp(video_id, prefs)
            logger.info(f"[transcript] recovered via yt-dlp ({lang})")
        except TranscriptError:
            raise
        except Exception as exc2:  # pragma: no cover
            raise TranscriptError(
                f"No transcript available for this video. Direct fetch was blocked "
                f"({primary_err}) and the yt-dlp fallback also failed ({exc2})."
            ) from exc2

    text = " ".join(seg["text"].replace("\n", " ").strip() for seg in segments)
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        raise TranscriptError("The transcript for this video was empty.")

    return TranscriptResult(
        video_id=video_id, text=text, language=lang, segments=segments
    )
