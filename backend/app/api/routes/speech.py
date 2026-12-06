"""Speech routes — Whisper transcription for voice tutoring."""
from __future__ import annotations

import os
import tempfile

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from ...schemas import TranscriptionResponse
from ...speech import TranscriptionError, transcribe

router = APIRouter(prefix="/speech", tags=["speech"])


@router.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe_audio(
    file: UploadFile = File(...),
    language: str | None = Form(default=None),
):
    suffix = os.path.splitext(file.filename or "audio.wav")[1] or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        path = tmp.name
    try:
        result = transcribe(path, language=language)
    except TranscriptionError as exc:
        # Real failure -> real error. No stub transcripts.
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    finally:
        try:
            os.remove(path)
        except OSError:
            pass
    return TranscriptionResponse(**result)
