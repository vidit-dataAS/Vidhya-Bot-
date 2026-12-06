"""Pydantic request/response models."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field


# --- Auth ---
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    name: str = "Learner"
    role: str = "student"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    name: str


class UserResponse(BaseModel):
    email: EmailStr
    name: str
    role: str


# --- Chat / agents ---
class ChatRequest(BaseModel):
    query: str
    language: str = "en"          # target language code
    role: str = "student"
    level: str = "beginner"
    auto_detect_language: bool = True


class ChatResponse(BaseModel):
    response: str
    intent: str
    detected_language: str
    language: str
    quiz: Dict[str, Any] = {}
    quality: Dict[str, Any] = {}
    sources: List[Dict[str, Any]] = []
    trace: List[Dict[str, Any]] = []


# --- RAG ---
class IngestRequest(BaseModel):
    text: str
    source: str = "user-upload"


class IngestResponse(BaseModel):
    chunks_added: int
    total_documents: int


class SearchResponse(BaseModel):
    query: str
    results: List[Dict[str, Any]]


# --- Speech ---
class TranscriptionResponse(BaseModel):
    text: str
    language: str


# --- YouTube summarization ---
class YouTubeSummarizeRequest(BaseModel):
    url: Optional[str] = None          # YouTube URL or 11-char video id
    transcript: Optional[str] = None   # optional: provide raw transcript directly
    language: str = "en"               # target output language
    level: str = "beginner"
    ingest: bool = True                # add transcript to the RAG knowledge base


class YouTubeSummarizeResponse(BaseModel):
    summary: str
    title: Optional[str] = None
    video_id: Optional[str] = None
    language: str
    transcript_language: Optional[str] = None
    transcript_chars: int = 0
    ingested_chunks: int = 0
    quality: Dict[str, Any] = {}
    trace: List[Dict[str, Any]] = []


# --- Translation ---
class TranslateRequest(BaseModel):
    text: str
    target_language: str


class TranslateResponse(BaseModel):
    translated: str
    target_language: str
