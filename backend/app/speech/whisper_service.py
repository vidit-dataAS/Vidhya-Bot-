"""Whisper-based speech-to-text — always live.

Loads the real Whisper model lazily on first use and transcribes actual audio.
Requires ffmpeg on PATH for decoding. Failures raise `TranscriptionError` so
the API surfaces a real error instead of returning an empty stub.
"""
from __future__ import annotations

import glob
import os
import shutil
from functools import lru_cache
from typing import Optional

from loguru import logger

from ..config import settings


class TranscriptionError(RuntimeError):
    """Raised when live transcription fails (model load, ffmpeg, bad audio)."""


def _candidate_ffmpeg_dirs() -> list[str]:
    """Common locations where ffmpeg lands on Windows (winget / choco)."""
    dirs: list[str] = []
    if settings.ffmpeg_dir:
        dirs.append(settings.ffmpeg_dir)
    local = os.environ.get("LOCALAPPDATA", "")
    if local:
        # winget (Gyan.FFmpeg) — versioned folder, so glob for the bin dir.
        dirs += glob.glob(
            os.path.join(local, "Microsoft", "WinGet", "Packages",
                         "Gyan.FFmpeg*", "**", "bin"),
            recursive=True,
        )
        dirs.append(os.path.join(local, "Microsoft", "WinGet", "Links"))
    dirs.append(r"C:\ProgramData\chocolatey\bin")
    return dirs


@lru_cache
def ensure_ffmpeg_on_path() -> Optional[str]:
    """Make sure ffmpeg is reachable, prepending its folder to PATH if needed.

    Whisper shells out to `ffmpeg` by name, so it must be on this process's PATH.
    Returns the resolved ffmpeg path, or None if it genuinely can't be found.
    """
    found = shutil.which("ffmpeg")
    if found:
        return found
    for d in _candidate_ffmpeg_dirs():
        exe = os.path.join(d, "ffmpeg.exe")
        if os.path.isfile(exe):
            os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")
            logger.info(f"ffmpeg located at {exe}; added to PATH.")
            return exe
    logger.warning("ffmpeg not found on PATH or in known install locations.")
    return None


@lru_cache
def _model():
    try:
        import whisper  # type: ignore
    except ImportError as exc:
        raise TranscriptionError(
            "openai-whisper is not installed. Run `pip install -r requirements.txt`."
        ) from exc

    logger.info(f"Loading Whisper model '{settings.whisper_model}'...")
    return whisper.load_model(settings.whisper_model)


def transcribe(audio_path: str, language: Optional[str] = None) -> dict:
    """Transcribe an audio file with the real Whisper model.

    Returns {text, language}. Raises TranscriptionError on any failure.
    """
    ensure_ffmpeg_on_path()
    try:
        result = _model().transcribe(audio_path, language=language)
    except TranscriptionError:
        raise
    except Exception as exc:
        logger.error(f"Whisper transcription failed: {exc}")
        raise TranscriptionError(
            f"Transcription failed: {exc}. Ensure ffmpeg is installed and the "
            f"audio is valid."
        ) from exc
    return {
        "text": result.get("text", "").strip(),
        "language": result.get("language", language or "en"),
    }
